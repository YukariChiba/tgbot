from utils.mapRender import deg2num, num2deg


def test_tile_coordinates_roundtrip():
    for lat, lon, zoom in [(0, 0, 0), (39.9, 116.4, 10), (-33.9, 151.2, 8)]:
        x, y = deg2num(lat, lon, zoom)
        rlat, rlon = num2deg(x, y, zoom)
        assert abs(rlat - lat) < 1e-6
        assert abs(rlon - lon) < 1e-6
