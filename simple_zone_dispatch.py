"""
Simple Zone and Dispatch System - Clean Implementation
Replaces the complex enhanced dispatch engine with a working solution
"""

import logging
from datetime import datetime, timedelta

class SimpleDispatch:
    """Simple dispatch system that actually works"""
    
    @staticmethod
    def find_available_driver(pickup_lat, pickup_lng, car_type, max_distance_km=20):
        """Find the nearest available driver within max distance"""
        try:
            # Import here to avoid circular imports
            from models import db, Driver, get_ist_time
            from utils.distance import haversine_distance
            
            # Get current time for fresh location check
            current_time = get_ist_time()
            fresh_threshold = current_time - timedelta(minutes=60)  # More lenient for testing
            
            # Get all available drivers with fresh locations (fixed Driver model references)
            available_drivers = Driver.query.filter(
                Driver.is_online == True,
                Driver.current_lat.isnot(None),
                Driver.current_lng.isnot(None),
                Driver.location_updated_at >= fresh_threshold,
                Driver.car_type == car_type
            ).all()
            
            # Filter out drivers who already have a ride assigned
            available_drivers = [d for d in available_drivers if not hasattr(d, 'current_ride') or d.current_ride is None]
            
            logging.info(f"Found {len(available_drivers)} available {car_type} drivers with fresh locations")
            
            # Find drivers within distance and sort by proximity
            nearby_drivers = []
            for driver in available_drivers:
                distance = haversine_distance(
                    pickup_lat, pickup_lng, 
                    driver.current_lat, driver.current_lng
                )
                if distance <= max_distance_km:
                    nearby_drivers.append({
                        'driver': driver,
                        'distance_km': distance
                    })
                    logging.info(f"Driver {driver.name} is {distance:.2f}km away")
            
            if not nearby_drivers:
                logging.warning(f"No {car_type} drivers found within {max_distance_km}km of pickup location")
                return None
            
            # Sort by distance and return closest driver
            nearby_drivers.sort(key=lambda x: x['distance_km'])
            closest_driver = nearby_drivers[0]['driver']
            
            logging.info(f"Selected closest driver: {closest_driver.name} ({nearby_drivers[0]['distance_km']:.2f}km away)")
            return closest_driver
            
        except Exception as e:
            logging.error(f"Error in simple dispatch: {str(e)}")
            return None
    
    @staticmethod
    def assign_ride_to_driver(ride_id, driver_id):
        """Assign a ride to a driver"""
        try:
            # Import here to avoid circular imports
            from models import db, Driver, Ride, get_ist_time
            
            ride = Ride.query.get(ride_id)
            driver = Driver.query.get(driver_id)
            
            if not ride or not driver:
                return False, "Ride or driver not found"
            
            if ride.status != 'pending':
                return False, f"Ride is not pending (status: {ride.status})"
            
            if not driver.is_online:
                return False, "Driver is not available"
            
            # Assign the ride
            ride.driver_id = driver.id
            ride.status = 'assigned'
            ride.accepted_at = get_ist_time()
            
            db.session.commit()
            
            logging.info(f"Successfully assigned ride {ride_id} to driver {driver.name}")
            return True, "Ride assigned successfully"
            
        except Exception as e:
            logging.error(f"Error assigning ride: {str(e)}")
            db.session.rollback()
            return False, str(e)

