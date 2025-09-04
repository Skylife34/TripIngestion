"""
Copyright (c) 2025 Jaquelin Mamani
All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, distribution,
or use of this software, via any medium, is strictly prohibited.

This software is provided for evaluation purposes only. Commercial use or
redistribution without explicit written permission from the copyright holder
is strictly forbidden.
"""
import re

def extract_coords(point_str):
    match = re.match(r"POINT \(([-0-9.]+) ([-0-9.]+)\)", point_str)
    if match:
        lon, lat = match.groups()
        return float(lat), float(lon)
    return None, None
