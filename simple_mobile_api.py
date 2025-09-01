"""
Simple Mobile API for driver locations - bypasses complex mobile.py issues
"""
from flask import Blueprint, jsonify
from models import Driver
import logging

simple_mobile_bp = Blueprint('simple_mobile', __name__)

@simple_mobile_bp.route('/mobile/driver_locations', methods=['GET'])
def get_driver_locations():
    """Simple endpoint to get online driver locations for the mobile app"""
    try:
        # Get all online drivers with GPS coordinates
        online_drivers = Driver.query.filter(
            Driver.is_online == True,
            Driver.current_lat.isnot(None),
            Driver.current_lng.isnot(None)
        ).all()
        
        driver_list = []
        for driver in online_drivers:
            driver_list.append({
                'id': driver.id,
                'name': driver.name,
                'lat': float(driver.current_lat),
                'lng': float(driver.current_lng),
                'car_type': driver.car_type,
                'is_online': True
            })
        
        return jsonify({
            'success': True,
            'data': {'drivers': driver_list},
            'count': len(driver_list),
            'message': f'Found {len(driver_list)} available drivers'
        })
        
    except Exception as e:
        logging.error(f"Simple mobile API error: {str(e)}")
        return jsonify({
            'success': False,
            'data': {'drivers': []},
            'count': 0,
            'message': 'Error getting driver locations'
        }), 500

@simple_mobile_bp.route('/mobile/active_drivers_count', methods=['GET'])
def get_active_drivers_count():
    """Get count of active drivers"""
    try:
        count = Driver.query.filter(Driver.is_online == True).count()
        return jsonify({
            'success': True,
            'count': count,
            'message': f'{count} active drivers found'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'count': 0,
            'message': 'Error getting driver count'
        }), 500