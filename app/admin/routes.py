from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from flask_login import login_required, current_user
from ..models import User, Role, EarthquakeRecord
from ..extensions import db, csrf
from ..utils.logging import log_activity
from ..services.bmkg import fetch_earthquake_statistics, fetch_approved_earthquake_statistics
from datetime import datetime, timedelta
import json
from io import BytesIO
import traceback
from urllib.parse import quote

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@login_required
def dashboard():
    users_count = User.query.count()
    # Only get active roles (admin and petugas)
    roles = Role.query.filter(Role.name.in_(['admin', 'petugas'])).all()
    
    role_distribution = {}
    role_labels = []
    role_data = []
    
    for role in roles:
        count = User.query.filter_by(role_id=role.id).count()
        if count > 0:  # Only include roles that have users
            role_distribution[role.name] = count
            role_labels.append(role.name.capitalize())
            role_data.append(count)
    
    # Get list of petugas users
    petugas_role = Role.query.filter_by(name='petugas').first()
    petugas_list = []
    if petugas_role:
        petugas_list = User.query.filter_by(role_id=petugas_role.id).order_by(User.full_name).all()
    
    try:
        earthquake_stats = fetch_approved_earthquake_statistics()
    except Exception as e:
        earthquake_stats = {
            "error": str(e),
            "daily_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
            "monthly_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
            "magnitude_distribution": {}
        }
    
    return render_template("admin/dashboard.html", 
                         users_count=users_count, 
                         roles=roles,
                         role_distribution=role_distribution,
                         role_labels=role_labels,
                         role_data=role_data,
                         petugas_list=petugas_list,
                         earthquake_stats=earthquake_stats)


@admin_bp.route("/users")
@login_required
def users():
    users = User.query.all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/earthquake-stats")
@login_required
def earthquake_stats():
    """Display earthquake statistics page (from approved records only)"""
    try:
        stats = fetch_approved_earthquake_statistics()
        return render_template("admin/earthquake_stats.html", stats=stats)
    except Exception as e:
        flash(f"Gagal mengambil data statistik gempa: {str(e)}", "error")
        return render_template("admin/earthquake_stats.html", stats={
            "error": str(e),
            "total_recent": 0,
            "total_felt": 0,
            "total_major": 0,
            "recent_earthquakes": [],
            "felt_earthquakes": [],
            "major_earthquakes": [],
            "magnitude_distribution": {},
            "monthly_stats": {},
            "depth_distribution": {}
        })


@admin_bp.route("/users/create", methods=["POST"])
@login_required
def create_user():
    """Create a new petugas user"""
    from flask_login import current_user
    
    username = request.form.get("username", "").strip().lower()
    full_name = request.form.get("full_name", "").strip()
    password = request.form.get("password", "")
    
    if not username or not full_name or not password:
        flash("Semua field harus diisi", "error")
        return redirect(url_for("admin.users"))
    
    if User.query.filter_by(username=username).first():
        flash(f"Username '{username}' sudah digunakan", "error")
        return redirect(url_for("admin.users"))
    
    petugas_role = Role.query.filter_by(name="petugas").first()
    if not petugas_role:
        flash("Role 'petugas' tidak ditemukan", "error")
        return redirect(url_for("admin.users"))
    
    new_user = User(
        username=username,
        full_name=full_name,
        role=petugas_role
    )
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    log_activity("create_user", user_id=current_user.id, details=f"Created petugas: {username}")
    flash(f"Petugas '{full_name}' berhasil ditambahkan", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@login_required
def set_user_role(user_id: int):
    role_name = request.form.get("role")
    role = Role.query.filter_by(name=role_name).first()
    user = User.query.get_or_404(user_id)
    if not role:
        flash("Role tidak ditemukan", "danger")
        return redirect(url_for("admin.users"))
    user.role = role
    db.session.commit()
    log_activity("set_user_role", details=f"user={user.username} role={role.name}")
    flash("Role diperbarui", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/update", methods=["POST"])
@login_required
def update_user(user_id: int):
    """Update user's username, full name, and optionally password"""
    try:
        user = User.query.get_or_404(user_id)
        
        new_username = request.form.get("username", "").strip().lower()
        new_full_name = request.form.get("full_name", "").strip()
        new_password = request.form.get("password", "").strip()
        
        if not new_username or not new_full_name:
            flash("Username dan nama lengkap harus diisi", "error")
            return redirect(url_for("admin.users"))
        
        # Check if username is already taken by another user
        existing_user = User.query.filter_by(username=new_username).first()
        if existing_user and existing_user.id != user.id:
            flash(f"Username '{new_username}' sudah digunakan oleh pengguna lain", "error")
            return redirect(url_for("admin.users"))
        
        old_username = user.username
        old_full_name = user.full_name
        
        user.username = new_username
        user.full_name = new_full_name
        
        # Update password only if provided
        password_updated = False
        if new_password:
            user.set_password(new_password)
            password_updated = True
        
        db.session.commit()
        
        details = f"Updated user: {old_username} -> {new_username}, {old_full_name} -> {new_full_name}"
        if password_updated:
            details += " (password changed)"
        
        log_activity("update_user", user_id=current_user.id, details=details)
        
        success_msg = f"Data pengguna '{new_full_name}' berhasil diperbarui"
        if password_updated:
            success_msg += " (termasuk password)"
        flash(success_msg, "success")
        return redirect(url_for("admin.users"))
        
    except Exception as e:
        print(f"Error updating user: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f"Gagal memperbarui pengguna: {str(e)}", "error")
        return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
def delete_user(user_id: int):
    """Delete a user"""
    try:
        user = User.query.get_or_404(user_id)
        
        if user.id == current_user.id:
            flash("Anda tidak dapat menghapus akun sendiri", "error")
            return redirect(url_for("admin.users"))
        
        if user.role and user.role.name == 'admin':
            admin_count = User.query.join(Role).filter(Role.name == 'admin').count()
            if admin_count <= 1:
                flash("Tidak dapat menghapus admin terakhir", "error")
                return redirect(url_for("admin.users"))
        
        username = user.username
        full_name = user.full_name
        
        # Update foreign key references before deleting user
        EarthquakeRecord.query.filter_by(created_by_user_id=user.id).update({'created_by_user_id': None})
        EarthquakeRecord.query.filter_by(approved_by_user_id=user.id).update({'approved_by_user_id': None})
        
        
        db.session.delete(user)
        db.session.commit()
        
        log_activity("delete_user", user_id=current_user.id, 
                    details=f"Deleted user: {username} ({full_name})")
        
        flash(f"Pengguna '{full_name}' berhasil dihapus", "success")
        return redirect(url_for("admin.users"))
        
    except Exception as e:
        print(f"Error deleting user: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f"Gagal menghapus pengguna: {str(e)}", "error")
        return redirect(url_for("admin.users"))


def _get_earthquake_reports_data(start_date='', end_date='', magnitude_filter=''):
    """Helper function to get earthquake reports data"""
    query = EarthquakeRecord.query.filter_by(is_approved=True)
    
    if start_date:
        try:
            start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(EarthquakeRecord.fetched_at >= start_datetime)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(EarthquakeRecord.fetched_at < end_datetime)
        except ValueError:
            pass
    
    earthquakes = query.order_by(EarthquakeRecord.fetched_at.desc()).all()
    
    earthquake_reports = []
    for eq in earthquakes:
        try:
            data_json = json.loads(eq.data_json) if isinstance(eq.data_json, str) else eq.data_json
            
            try:
                magnitude_float = float(eq.magnitude) if eq.magnitude else 0.0
            except (ValueError, TypeError):
                magnitude_float = 0.0
            
            if magnitude_filter:
                try:
                    # Handle range filter (e.g., "1-1.9", "2-2.9", "7+")
                    if magnitude_filter == '7+':
                        # For 7+, show all earthquakes >= 7.0
                        if magnitude_float < 7.0:
                            continue
                    elif '-' in magnitude_filter:
                        # Parse range like "1-1.9" or "2-2.9"
                        parts = magnitude_filter.split('-')
                        min_mag = float(parts[0])
                        # For range like "1-1.9", max is next integer (2.0)
                        # So range 1-1.9 means >= 1.0 and < 2.0
                        max_mag = int(min_mag) + 1
                        # Skip if magnitude is outside the range
                        if magnitude_float < min_mag or magnitude_float >= max_mag:
                            continue
                    else:
                        # Fallback for single value (shouldn't happen with new UI)
                        max_magnitude = float(magnitude_filter)
                        if magnitude_float > max_magnitude:
                            continue
                except ValueError:
                    pass
            
            approved_by_name = "System"
            if eq.approved_by:
                approved_by_name = eq.approved_by.full_name or eq.approved_by.username
            
            report_data = {
                'id': eq.id,
                'tanggal': data_json.get('tanggal', 'N/A'),
                'jam': data_json.get('jam', 'N/A'),
                'datetime': data_json.get('datetime', ''),
                'magnitude': eq.magnitude or 'N/A',
                'magnitude_float': magnitude_float,
                'wilayah': eq.location or data_json.get('wilayah', 'N/A'),
                'kedalaman': data_json.get('kedalaman', f"{eq.depth_km} km" if eq.depth_km else 'N/A'),
                'depth_km': eq.depth_km,
                'lintang': data_json.get('lintang', 'N/A'),
                'bujur': data_json.get('bujur', 'N/A'),
                'coordinates': data_json.get('coordinates', ''),
                'dirasakan': data_json.get('dirasakan', 'Tidak dilaporkan'),
                'potensi': data_json.get('potensi', 'N/A'),
                'shakemap': data_json.get('shakemap', ''),
                'mmi_scale': data_json.get('mmi_scale', {}),
                'fetched_at': eq.fetched_at.strftime('%Y-%m-%d %H:%M:%S') if eq.fetched_at else 'N/A',
                'approved_at': eq.approved_at.strftime('%Y-%m-%d %H:%M:%S') if eq.approved_at else 'N/A',
                'approved_by': approved_by_name,
                'created_by': eq.created_by.full_name if eq.created_by else 'System'
            }
            
            earthquake_reports.append(report_data)
            
        except Exception as e:
            print(f"Error parsing earthquake {eq.id}: {e}")
            continue
    
    return earthquake_reports


@admin_bp.route("/report")
@login_required
def report():
    """Halaman laporan gempa bumi dengan data lengkap"""
    try:
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        magnitude_filter = request.args.get('magnitude', '')
        
        earthquake_reports = _get_earthquake_reports_data(start_date, end_date, magnitude_filter)
        
        total_count = len(earthquake_reports)
        major_count = sum(1 for eq in earthquake_reports if eq.get('magnitude_float', 0) >= 5.0)
        felt_count = sum(1 for eq in earthquake_reports if eq.get('dirasakan', '') != 'Tidak dilaporkan' and eq.get('dirasakan', '') != 'N/A')
        
        return render_template("admin/report.html",
                             earthquakes=earthquake_reports,
                             total_count=total_count,
                             major_count=major_count,
                             felt_count=felt_count,
                             start_date=start_date,
                             end_date=end_date,
                             magnitude_filter=magnitude_filter)
                             
    except Exception as e:
        flash(f"Error loading report: {str(e)}", "error")
        return render_template("admin/report.html",
                             earthquakes=[],
                             total_count=0,
                             major_count=0,
                             felt_count=0,
                             start_date='',
                             end_date='',
                             magnitude_filter='')


@admin_bp.route("/report/pdf")
@csrf.exempt
@login_required
def report_pdf():
    """Generate PDF report untuk laporan gempa bumi"""
    try:
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        magnitude_filter = request.args.get('magnitude', '')
        
        print(f"DEBUG: Generating PDF with filters - start_date: {start_date}, end_date: {end_date}, magnitude: {magnitude_filter}")
        
        earthquake_reports = _get_earthquake_reports_data(start_date, end_date, magnitude_filter)
        print(f"DEBUG: Found {len(earthquake_reports)} earthquake reports")
        
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
            import os
            
            print("DEBUG: ReportLab imported successfully")
            
        except ImportError as import_error:
            import sys
            print(f"ERROR: ReportLab import failed: {import_error}")
            print(f"Python executable: {sys.executable}")
            print(f"Python version: {sys.version}")
            print(traceback.format_exc())
            flash("Library ReportLab tidak ditemukan. Pastikan aplikasi berjalan dengan virtual environment yang benar. Gunakan run_app.bat untuk menjalankan aplikasi.", "error")
            return redirect(url_for('admin.report'))
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=72)
        
        elements = []
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#00000'),
            spaceAfter=15,
            spaceBefore=10,
            alignment=TA_CENTER,
            fontName='Times-Bold',
            leading=32
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#00000'),
            spaceAfter=25,
            alignment=TA_CENTER,
            fontName='Times-Roman'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#000000'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Times-Bold',
            leading=20
        )
        
        # Header dengan logo di sebelah kiri title
        try:
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo-bmkg.png')
            if os.path.exists(logo_path):
                logo = Image(logo_path, width=0.8*inch, height=1*inch)
                
                # Buat title dan subtitle dalam satu cell
                title_text = Paragraph("LAPORAN GEMPA BUMI", title_style)
                subtitle_text = Paragraph("Badan Meteorologi, Klimatologi dan Geofisika", subtitle_style)
                
                # Buat table dengan 2 kolom: logo di kiri, title+subtitle di kanan
                header_data = [[logo, [title_text, subtitle_text]]]
                header_table = Table(header_data, colWidths=[1.2*inch, 5.0*inch])
                header_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (0, 0), 'CENTER'),
                    ('VALIGN', (0, 0), (0, 0), 'MIDDLE'),
                    ('ALIGN', (1, 0), (1, 0), 'CENTER'),
                    ('VALIGN', (1, 0), (1, 0), 'MIDDLE'),
                ]))
                elements.append(header_table)
            else:
                # Jika logo tidak ada, tampilkan title dan subtitle biasa
                title = Paragraph("LAPORAN GEMPA BUMI", title_style)
                elements.append(title)
                subtitle = Paragraph("Badan Meteorologi, Klimatologi dan Geofisika", subtitle_style)
                elements.append(subtitle)
        except Exception as e:
            print(f"Warning: Could not add logo: {e}")
            # Fallback jika ada error
            title = Paragraph("LAPORAN GEMPA BUMI", title_style)
            elements.append(title)
            subtitle = Paragraph("Badan Meteorologi, Klimatologi dan Geofisika", subtitle_style)
            elements.append(subtitle)
        
        elements.append(Spacer(1, 0.5*inch))
        
        info_style = ParagraphStyle(
            'InfoStyle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.black,
            spaceAfter=8,
            alignment=TA_LEFT,
            fontName='Times-Roman',
            leading=20
        )
        
        periode_text = f"{start_date if start_date else 'Semua Data'} - {end_date if end_date else 'Semua Data'}"
        # Format magnitude text based on filter type
        if magnitude_filter:
            if magnitude_filter == '7+':
                magnitude_text = '≥ 7.0 SR (Gempa Besar)'
            elif '-' in magnitude_filter:
                magnitude_text = f'M {magnitude_filter} SR'
            else:
                magnitude_text = f'≤ {magnitude_filter} SR'
        else:
            magnitude_text = 'Semua Magnitudo'
        tanggal_cetak = datetime.now().strftime('%d %B %Y, %H:%M:%S WIB')
        
        info_text = f"""<b>Periode Laporan</b>  : {periode_text}<br/>
                        <b>Filter Magnitudo</b> : {magnitude_text}<br/>
                        <b>Tanggal Cetak</b>    : {tanggal_cetak}<br/>
                        <b>Total Data</b>   : {len(earthquake_reports)} gempa"""
        
        info_paragraph = Paragraph(info_text, info_style)
        elements.append(info_paragraph)
        elements.append(Spacer(1 , 0.05*inch))
        
        total_count = len(earthquake_reports)
        major_count = sum(1 for eq in earthquake_reports if eq.get('magnitude_float', 0) >= 5.0)
        felt_count = sum(1 for eq in earthquake_reports if eq.get('dirasakan', '') != 'Tidak dilaporkan' and eq.get('dirasakan', '') != 'N/A')
        
        stats_heading = Paragraph("Statistik Gempa Bumi", heading_style)
        elements.append(stats_heading)
        
        stats_data = [
            ['Total Gempa', f"{total_count}"],
            ['Gempa Besar (M 5.0+)', f"{major_count}"]
        ]
        
        stats_table = Table(stats_data, colWidths=[4.0*inch, 2.1*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8eaf6')),
            ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#3f51b5')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (0, -1), 'Times-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Times-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#7986cb')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(stats_table)
        elements.append(Spacer(1, 0.25*inch))
        
        if earthquake_reports:
            data_heading = Paragraph("Data Gempa Bumi", heading_style)
            elements.append(data_heading)
            
            table_data = [['No', 'Tanggal', 'Jam', 'Koordinat', 'Kedalaman', 'Magnitudo']]
            
            for idx, eq in enumerate(earthquake_reports, 1):
                koordinat = 'N/A'
                if eq.get('lintang') and eq.get('lintang') != 'N/A' and eq.get('bujur') and eq.get('bujur') != 'N/A':
                    lintang = eq.get('lintang', '').strip()
                    bujur = eq.get('bujur', '').strip()
                    koordinat = f"{lintang} {bujur}"
                elif eq.get('coordinates'):
                    koordinat = eq.get('coordinates', 'N/A')
                    if len(koordinat) > 15:
                        koordinat = koordinat[:15] + "..."
                
                kedalaman = eq.get('kedalaman', 'N/A')
                if kedalaman == 'N/A' and eq.get('depth_km'):
                    kedalaman = f"{eq.get('depth_km')} km"
                
                row = [
                    str(idx),
                    eq.get('tanggal', 'N/A'),
                    eq.get('jam', 'N/A'),
                    koordinat,
                    kedalaman,
                    f"{eq.get('magnitude', 'N/A')} SR"
                ]
                table_data.append(row)
            
            col_widths = [0.4*inch, 1.2*inch, 1.0*inch, 1.5*inch, 1.0*inch, 1.0*inch]
            data_table = Table(table_data, colWidths=col_widths, repeatRows=1)
            data_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('ALIGN', (3, 0), (3, 0), 'CENTER'),  # Koordinat center
                ('ALIGN', (5, 0), (5, 0), 'CENTER'),  # Magnitudo center
                ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                ('LEFTPADDING', (0, 0), (-1, 0), 8),
                ('RIGHTPADDING', (0, 0), (-1, 0), 8),
                
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # No center
                ('ALIGN', (3, 1), (3, -1), 'CENTER'),  # Koordinat center
                ('ALIGN', (4, 1), (4, -1), 'CENTER'),  # Kedalaman center
                ('ALIGN', (5, 1), (5, -1), 'CENTER'),  # Magnitudo center
                ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
                ('TOPPADDING', (0, 1), (-1, -1), 10),
                ('LEFTPADDING', (0, 1), (-1, -1), 8),
                ('RIGHTPADDING', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e0e0e0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(data_table)
            
            elements.append(Spacer(1, 0.2*inch))
            note_style = ParagraphStyle(
                'NoteStyle',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.HexColor('#757575'),
                spaceAfter=5,
                fontName='Times-Roman'  # Gunakan Times Roman, italic akan di-handle oleh tag <i> di HTML
            )
            note = Paragraph("<i>Catatan: Data gempa bumi ini berasal dari Badan Meteorologi, Klimatologi dan Geofisika (BMKG)</i>", note_style)
            elements.append(note)
            
            elements.append(Spacer(1, 0.5*inch))
            signature_style = ParagraphStyle(
                'SignatureStyle',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.black,
                spaceAfter=5,
                alignment=TA_RIGHT,
                fontName='Times-Roman'
            )
            
            admin_name = "Nama Admin"
            if current_user and current_user.is_authenticated:
                admin_name = current_user.full_name or current_user.username or "Nama Admin"
            
            signature_text = f"<b>{admin_name}</b><br/><br/><br/><br/>Administrator"
            signature_paragraph = Paragraph(signature_text, signature_style)
            elements.append(signature_paragraph)
            
        else:
            no_data_style = ParagraphStyle(
                'NoDataStyle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#757575'),
                spaceAfter=10,
                alignment=TA_CENTER,
                fontName='Times-Roman'
            )
            no_data = Paragraph("Tidak ada data gempa yang ditemukan sesuai filter yang dipilih.", no_data_style)
            elements.append(no_data)
        
        elements.append(Spacer(1, 0.3*inch))
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#9e9e9e'),
            spaceAfter=5,
            alignment=TA_CENTER,
            fontName='Times-Roman'
        )
        footer = Paragraph(f"Dicetak pada: {datetime.now().strftime('%d %B %Y, %H:%M:%S WIB')} | Total Data: {len(earthquake_reports)} gempa", footer_style)
        elements.append(footer)
        
        doc.build(elements)
        
        pdf = buffer.getvalue()
        buffer.close()
        
        if not pdf or len(pdf) == 0:
            print("ERROR: PDF is empty")
            flash("Gagal membuat file PDF. File kosong.", "error")
            return redirect(url_for('admin.report'))
        
        filename = f'laporan_gempa_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        
        response = make_response(pdf)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Length'] = str(len(pdf))
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"; filename*=UTF-8\'\'{quote(filename)}'
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        
        log_activity("export_pdf_report", details=f"Exported report with {len(earthquake_reports)} earthquakes")
        
        print(f"DEBUG: PDF generated successfully - Size: {len(pdf)} bytes, Filename: {filename}")
        print(f"DEBUG: Response headers: Content-Type={response.headers.get('Content-Type')}, Content-Disposition={response.headers.get('Content-Disposition')}")
        return response
        
    except Exception as e:
        print(f"ERROR: Exception in report_pdf: {str(e)}")
        print(traceback.format_exc())
        flash(f"Error generating PDF: {str(e)}", "error")
        return redirect(url_for('admin.report'))
