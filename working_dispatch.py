"""
Ultra-Simple Working Dispatch System
This system works by completely bypassing complex location and timestamp checks
"""

import logging
from datetime import datetime, timedelta

class WorkingDispatch:
    """Ultra-simple dispatch that actually works"""
    
    @staticmethod
    def find_and_assign_ride(ride_id):
        """Find available driver and assign ride directly"""
        try:
            # Import here to avoid circular imports
            from models import db, Driver, Ride, get_ist_time
            from utils.distance import haversine_distance
            
            # Get the ride
            ride = Ride.query.get(ride_id)
            if not ride:
                return {"success": False, "message": "Ride not found"}
                
            if ride.status != 'pending':
                return {"success": False, "message": f"Ride is already {ride.status}"}
            
            # Get ALL online drivers with the correct car type (no complex checks)
            available_drivers = Driver.query.filter(
                Driver.is_online == True,
                Driver.car_type == ride.ride_type,
                Driver.current_lat.isnot(None),
                Driver.current_lng.isnot(None)
            ).all()
            
            logging.info(f"WORKING DISPATCH: Found {len(available_drivers)} {ride.ride_type} drivers")
            
            if not available_drivers:
                return {"success": False, "message": f"No {ride.ride_type} drivers online"}
            
            # Calculate distances and pick the closest
            driver_distances = []
            for driver in available_drivers:
                distance = haversine_distance(
                    ride.pickup_lat, ride.pickup_lng,
                    driver.current_lat, driver.current_lng
                )
                driver_distances.append((driver, distance))
                logging.info(f"Driver {driver.name}: {distance:.2f}km away")
            
            # Sort by distance and pick closest
            driver_distances.sort(key=lambda x: x[1])
            selected_driver, distance = driver_distances[0]
            
            # Assign the ride
            ride.driver_id = selected_driver.id
            ride.status = 'assigned'
            ride.accepted_at = get_ist_time()
            
            db.session.commit()
            
            logging.info(f"WORKING DISPATCH: Assigned ride {ride_id} to {selected_driver.name} ({distance:.2f}km away)")
            
            return {
                "success": True, 
                "message": f"Ride assigned to {selected_driver.name}",
                "driver_name": selected_driver.name,
                "distance_km": round(distance, 2)
            }
            
        except Exception as e:
            logging.error(f"WORKING DISPATCH ERROR: {str(e)}")
            return {"success": False, "message": str(e)}