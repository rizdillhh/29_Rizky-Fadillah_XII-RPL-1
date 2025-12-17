from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy.orm import joinedload
from ..models import EarthquakeRecord
from ..extensions import db
from ..utils.logging import log_activity
from ..services.bmkg import fetch_earthquake_statistics, fetch_recent_earthquakes, fetch_latest_earthquake, fetch_approved_earthquake_statistics
import json
from datetime import datetime

petugas_bp = Blueprint("petugas", __name__)


@petugas_bp.route("/")
@login_required
def dashboard():
    try:
        earthquake_stats = fetch_approved_earthquake_statistics()
    except Exception as e:
        earthquake_stats = {
            "error": str(e),
            "daily_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
            "monthly_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []}
        }
    
    return render_template("petugas/dashboard.html", earthquake_stats=earthquake_stats)


@petugas_bp.route("/records")
@login_required
def records():
    quakes = EarthquakeRecord.query.options(joinedload(EarthquakeRecord.created_by)).order_by(EarthquakeRecord.fetched_at.desc()).limit(20).all()
    
    from flask import session
    pending_earthquake_data = session.get('pending_earthquake_data', None)
    
    return render_template("petugas/records.html", 
                         quakes=quakes,
                         pending_earthquake_data=pending_earthquake_data)


@petugas_bp.route("/records/earthquake/new", methods=["POST"]) 
@login_required
def add_quake_record():
    location = request.form.get("location") or ""
    magnitude = request.form.get("magnitude") or ""
    depth_km = request.form.get("depth_km") or ""
    data_json = request.form.get("data_json") or "{}"
    
    from flask import session
    pending_data = session.get('pending_earthquake_data', {})
    
    if pending_data:
        pending_data.update({
            "magnitude": magnitude,
            "kedalaman": depth_km + " km" if depth_km else "",
            "dirasakan": request.form.get("dirasakan", ""),
            "potensi": request.form.get("potensi", "")
        })
        data_json = json.dumps(pending_data)
        location = pending_data.get("wilayah", location)
    
    rec = EarthquakeRecord(
        location=location,
        magnitude=magnitude,
        depth_km=depth_km,
        data_json=data_json,
        created_by_user_id=current_user.id,
        is_approved=True,
        approved_at=datetime.utcnow(),
        approved_by_user_id=current_user.id
    )
    db.session.add(rec)
    db.session.commit()
    
    if 'pending_earthquake_data' in session:
        del session['pending_earthquake_data']
    
    log_activity("add_quake_record", user_id=current_user.id, details=f"{location}")
    flash("Data gempa berhasil divalidasi dan dipublikasikan", "success")
    return redirect(url_for("petugas.records"))


@petugas_bp.route("/records/cancel_pending", methods=["POST"])
@login_required
def cancel_pending_earthquake():
    """Cancel pending earthquake data"""
    from flask import session
    if 'pending_earthquake_data' in session:
        del session['pending_earthquake_data']
    flash("Validasi data gempa dibatalkan", "info")
    return redirect(url_for("petugas.records"))


@petugas_bp.route("/notifications")
@login_required
def notifications():
    """Display earthquake notifications for approval"""
    try:
        latest_earthquake = fetch_latest_earthquake()
        
        pending_earthquakes_db = EarthquakeRecord.query.filter_by(is_approved=False).order_by(EarthquakeRecord.fetched_at.desc()).all()
        
        pending_earthquakes = []
        
        for eq in pending_earthquakes_db:
            try:
                data_json = json.loads(eq.data_json) if isinstance(eq.data_json, str) else eq.data_json
                
                earthquake_data = {
                    "datetime": data_json.get('datetime', ''),
                    "tanggal": data_json.get('tanggal', ''),
                    "jam": data_json.get('jam', ''),
                    "magnitude": eq.magnitude,
                    "kedalaman": data_json.get('kedalaman', f"{eq.depth_km} km"),
                    "lintang": data_json.get('lintang', ''),
                    "bujur": data_json.get('bujur', ''),
                    "wilayah": eq.location,
                    "potensi": data_json.get('potensi', ''),
                    "dirasakan": data_json.get('dirasakan', ''),
                    "shakemap": data_json.get('shakemap', ''),
                    "coordinates": data_json.get('coordinates', ''),
                    "mmi_scale": data_json.get('mmi_scale', ''),
                    "db_id": eq.id  # Add database ID for reset functionality
                }
                pending_earthquakes.append(earthquake_data)
            except:
                continue
        
        if latest_earthquake and not latest_earthquake.get("error"):
            approved_earthquakes = EarthquakeRecord.query.filter_by(is_approved=True).all()
            approved_ids = set()
            
            for approved in approved_earthquakes:
                try:
                    data_json = json.loads(approved.data_json) if isinstance(approved.data_json, str) else approved.data_json
                except:
                    data_json = {}
                
                eq_id = f"{data_json.get('datetime', '')}_{approved.location}_{approved.magnitude}"
                approved_ids.add(eq_id)
            
            eq_id = f"{latest_earthquake.get('datetime', '')}_{latest_earthquake.get('wilayah', '')}_{latest_earthquake.get('magnitude', '')}"
            
            already_in_pending = False
            for pending_eq in pending_earthquakes:
                pending_eq_id = f"{pending_eq.get('datetime', '')}_{pending_eq.get('wilayah', '')}_{pending_eq.get('magnitude', '')}"
                if pending_eq_id == eq_id:
                    already_in_pending = True
                    break
            
            if eq_id not in approved_ids and not already_in_pending:
                latest_earthquake["db_id"] = None  # No database ID for new earthquakes
                pending_earthquakes.insert(0, latest_earthquake)
        
        return render_template("petugas/notifications.html", recent_earthquakes=pending_earthquakes)
            
    except Exception as e:
        flash(f"Gagal mengambil data gempa: {str(e)}", "error")
        return render_template("petugas/notifications.html", recent_earthquakes=[])


@petugas_bp.route("/approve_earthquake", methods=["POST"])
@login_required
def approve_earthquake():
    """Approve earthquake and save directly to database"""
    try:
        earthquake_data_str = request.form.get("earthquake_data", "{}")
        
        print(f"Raw earthquake_data: {earthquake_data_str}")
        print(f"Data type: {type(earthquake_data_str)}")
        print(f"Data length: {len(earthquake_data_str)}")
        
        import html
        earthquake_data_str = html.unescape(earthquake_data_str)
        
        try:
            earthquake_data = json.loads(earthquake_data_str)
        except json.JSONDecodeError as json_err:
            print(f"JSON decode error: {json_err}")
            print(f"Problematic data: {repr(earthquake_data_str)}")
            flash(f"Error parsing data gempa: {str(json_err)}", "error")
            return redirect(url_for("petugas.notifications"))
        
        if not earthquake_data:
            flash("Data gempa tidak valid", "error")
            return redirect(url_for("petugas.notifications"))
        
        if earthquake_data.get("db_id"):
            existing_eq = EarthquakeRecord.query.get(earthquake_data["db_id"])
            if existing_eq:
                existing_eq.is_approved = True
                existing_eq.approved_at = datetime.utcnow()
                existing_eq.approved_by_user_id = current_user.id
                db.session.commit()
                
                log_activity("approve_earthquake", user_id=current_user.id, 
                            details=f"Re-approved existing earthquake: {earthquake_data.get('wilayah', '')} M{earthquake_data.get('magnitude', '')}")
                
                flash("Gempa berhasil disetujui ulang dan dipublikasikan!", "success")
                return redirect(url_for("petugas.notifications"))
        
        print(f"[APPROVE] Dirasakan value: {earthquake_data.get('dirasakan', 'NOT_FOUND')}")
        print(f"[APPROVE] Full earthquake_data keys: {list(earthquake_data.keys())}")
        
        rec = EarthquakeRecord(
            location=earthquake_data.get("wilayah", ""),
            magnitude=earthquake_data.get("magnitude", ""),
            depth_km=earthquake_data.get("kedalaman", "").replace(" km", ""),
            data_json=json.dumps(earthquake_data),
            created_by_user_id=current_user.id,
            is_approved=True,
            approved_at=datetime.utcnow(),
            approved_by_user_id=current_user.id
        )
        db.session.add(rec)
        db.session.commit()
        
        log_activity("approve_earthquake", user_id=current_user.id, 
                    details=f"Approved earthquake directly: {earthquake_data.get('wilayah', '')} M{earthquake_data.get('magnitude', '')}")
        
        flash("Gempa disetujui dan langsung dipublikasikan!", "success")
        return redirect(url_for("petugas.notifications"))
        
    except Exception as e:
        print(f"Unexpected error in approve_earthquake: {str(e)}")
        flash(f"Gagal menyetujui gempa: {str(e)}", "error")
        return redirect(url_for("petugas.notifications"))


@petugas_bp.route("/reject_earthquake", methods=["POST"])
@login_required
def reject_earthquake():
    """Reject earthquake and redirect to records for manual validation"""
    try:
        earthquake_data_str = request.form.get("earthquake_data", "{}")
        
        import html
        earthquake_data_str = html.unescape(earthquake_data_str)
        
        try:
            earthquake_data = json.loads(earthquake_data_str)
        except json.JSONDecodeError as json_err:
            print(f"JSON decode error in reject: {json_err}")
            print(f"Problematic data: {repr(earthquake_data_str)}")
            flash(f"Error parsing data gempa: {str(json_err)}", "error")
            return redirect(url_for("petugas.notifications"))
        
        if not earthquake_data:
            flash("Data gempa tidak valid", "error")
            return redirect(url_for("petugas.notifications"))
        
        from flask import session
        session['pending_earthquake_data'] = earthquake_data
        
        log_activity("reject_earthquake", user_id=current_user.id, 
                    details=f"Rejected earthquake for manual validation: {earthquake_data.get('wilayah', '')} M{earthquake_data.get('magnitude', '')}")
        
        flash("Gempa ditolak! Silakan validasi manual di halaman Records", "info")
        return redirect(url_for("petugas.records"))
        
    except Exception as e:
        print(f"Unexpected error in reject_earthquake: {str(e)}")
        flash(f"Gagal menolak gempa: {str(e)}", "error")
        return redirect(url_for("petugas.notifications"))


@petugas_bp.route("/reset_earthquake", methods=["POST"])
@login_required
def reset_earthquake():
    """Reset approved earthquake back to pending status"""
    try:
        earthquake_id = request.form.get("earthquake_id")
        
        if not earthquake_id:
            flash("ID gempa tidak valid", "error")
            return redirect(url_for("petugas.records"))
        
        earthquake = EarthquakeRecord.query.get(earthquake_id)
        
        if not earthquake:
            flash("Data gempa tidak ditemukan", "error")
            return redirect(url_for("petugas.records"))
        
        if not earthquake.is_approved:
            flash("Gempa ini belum disetujui", "warning")
            return redirect(url_for("petugas.records"))
        
        earthquake.is_approved = False
        earthquake.approved_at = None
        earthquake.approved_by_user_id = None
        
        earthquake.fetched_at = datetime.utcnow()
        
        db.session.commit()
        
        log_activity("reset_earthquake", user_id=current_user.id, 
                    details=f"Reset earthquake back to pending: {earthquake.location} M{earthquake.magnitude}")
        
        flash(f"Gempa {earthquake.location} M{earthquake.magnitude} berhasil direset dan kembali ke status pending!", "success")
        return redirect(url_for("petugas.notifications"))
        
    except Exception as e:
        print(f"Unexpected error in reset_earthquake: {str(e)}")
        flash(f"Gagal mereset gempa: {str(e)}", "error")
        return redirect(url_for("petugas.records"))


@petugas_bp.route("/delete_earthquake", methods=["POST"])
@login_required
def delete_earthquake():
    """Delete earthquake record permanently"""
    try:
        earthquake_id = request.form.get("earthquake_id")
        
        if not earthquake_id:
            flash("ID gempa tidak valid", "error")
            return redirect(url_for("petugas.records"))
        
        earthquake = EarthquakeRecord.query.get(earthquake_id)
        
        if not earthquake:
            flash("Data gempa tidak ditemukan", "error")
            return redirect(url_for("petugas.records"))
        
        location = earthquake.location
        magnitude = earthquake.magnitude
        
        db.session.delete(earthquake)
        db.session.commit()
        
        log_activity("delete_earthquake", user_id=current_user.id, 
                    details=f"Deleted earthquake: {location} M{magnitude}")
        
        flash(f"Gempa {location} M{magnitude} berhasil dihapus!", "success")
        return redirect(url_for("petugas.records"))
        
    except Exception as e:
        print(f"Unexpected error in delete_earthquake: {str(e)}")
        flash(f"Gagal menghapus gempa: {str(e)}", "error")
    return redirect(url_for("petugas.records"))
