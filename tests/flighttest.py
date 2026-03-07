import sys
sys.path.append('../')  # Add the parent directory to the path to import modules

import unittest
from unittest.mock import MagicMock
from datetime import datetime, timedelta

from enums import RunwayMode, RunwayStatus, AircraftLocation, FlightType

from runway import Runway 
from flight import Flight

