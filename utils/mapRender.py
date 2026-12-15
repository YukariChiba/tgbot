import math
from io import BytesIO

import requests
from PIL import Image

#UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.0.0 Safari/537.36'
UA = 'tgbot@YukariChiba/1.0'


def deg2num(lat_deg: float, lon_deg: float, zoom: int) -> tuple[float, float]:
    lat_rad = math.radians(lat_deg)
    n = 2.0 ** zoom
    xtile = (lon_deg + 180.0) / 360.0 * n
    ytile = (1.0 - math.log(math.tan(lat_rad) +
                            (1 / math.cos(lat_rad))) / math.pi) / 2.0 * n
    return (xtile, ytile)


def num2deg(xtile: float, ytile: float, zoom: int) -> tuple[float, float]:
    n = 2.0 ** zoom
    lon_deg = xtile / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * ytile / n)))
    lat_deg = math.degrees(lat_rad)
    return (lat_deg, lon_deg)


def getImageCluster(lat_deg: float, lon_deg: float, lat_deg2: float, lon_deg2: float, zoom: int) -> Image.Image:
    smurl = r"https://tile.openstreetmap.org/{0}/{1}/{2}.png"
    xmax, ymin = deg2num(lat_deg2, lon_deg2, zoom)
    xmin, ymax = deg2num(lat_deg, lon_deg, zoom)
    xmax = math.ceil(xmax)
    ymax = math.ceil(ymax)
    xmin = math.floor(xmin)
    ymin = math.floor(ymin)
    Cluster = Image.new('RGB', ((xmax-xmin+1)*256, (ymax-ymin+1)*256))
    for xtile in range(xmin, xmax+1):
        for ytile in range(ymin,  ymax+1):
            imgurl = smurl.format(zoom, xtile, ytile)
            response = requests.get(
                imgurl, timeout=10, headers={'User-Agent': UA})
            response.raise_for_status()
            with Image.open(BytesIO(response.content)) as tile:
                Cluster.paste(tile, box=((xtile-xmin)*256,  (ytile-ymin)*256))
    return Cluster


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    import numpy as np
    a = getImageCluster(38.5, -77.04, 39.5,  -76.04, 4)
    fig = plt.figure()  # pyright: ignore[reportUnknownMemberType]
    fig.patch.set_facecolor('white')
    plt.imshow(np.asarray(a))  # pyright: ignore[reportUnknownMemberType]
    plt.show()  # pyright: ignore[reportUnknownMemberType]
