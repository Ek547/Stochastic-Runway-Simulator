import sys
sys.path.append('../')  # Add the parent directory to the path to import modules

import unittest
from unittest.mock import MagicMock
from datetime import datetime, timedelta

from enums import RunwayMode, RunwayStatus, AircraftLocation, FlightType

from runway import Runway 
from flight import Flight


make_runway = lambda **kwargs: Runway( 
    number=kwargs.get("number", 27),
    length=kwargs.get("length", 2500),
    bearing=kwargs.get("bearing", 270),
    mode=kwargs.get("mode", RunwayMode.LANDING_ONLY),
    status=kwargs.get("status", RunwayStatus.AVAILABLE),
)

# Tests for the Runway class
class TestRunwayInit(unittest.TestCase):
    # check the attributes

    def test_attributes_stored_correctly(self):
        rwy = make_runway()
        self.assertEqual(rwy.number, 27)
        self.assertEqual(rwy.length, 2500)
        self.assertEqual(rwy.bearing, 270)
        self.assertEqual(rwy.mode, RunwayMode.LANDING_ONLY)
        self.assertEqual(rwy.status, RunwayStatus.AVAILABLE)

    def test_initial_allocated_flight_is_none(self):
        rwy = make_runway()
        self.assertIsNone(rwy.allocatedFlight)

    def test_initial_vacant_time_is_none(self):
        rwy = make_runway()
        self.assertIsNone(rwy.vacant_time)


class TestRunwaySettersGetters(unittest.TestCase):
    # for the setters/getters

    def test_set_mode(self):
        rwy = make_runway()
        rwy.setMode(RunwayMode.MIXED_MODE)
        self.assertEqual(rwy.getMode(), RunwayMode.MIXED_MODE)

    def test_set_status(self):
        rwy = make_runway()
        rwy.setStatus(RunwayStatus.CLOSED)
        self.assertEqual(rwy.getStatus(), RunwayStatus.CLOSED)

    def test_is_available(self):
        rwy = make_runway()
        self.assertTrue(rwy.isAvailable())
        rwy.allocatedFlight = MagicMock() 
        self.assertFalse(rwy.isAvailable())

def make_flight():
    flight = Flight("", "", "", datetime.now(), FlightType.ARRIVAL)
    return flight

class TestRunwayAssignFree(unittest.TestCase):
    # for the assign/free functions

    def test_assign_flight_success(self):
        rwy = make_runway()
        flight = make_flight()
        current_time = datetime.now()
        result = rwy.assignFlight(flight, current_time)
        self.assertTrue(result)
        self.assertEqual(rwy.allocatedFlight, flight)
        self.assertIsNotNone(rwy.vacant_time)


    
if __name__ == '__main__':
    unittest.main()