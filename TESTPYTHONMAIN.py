import xml.etree.ElementTree as ET

tree = ET.parse("level1.tmx")
root = tree.getroot()

width = int(root.attrib["width"])
height = int(root.attrib["height"])

data = root.find("layer").find("data")
tiles = [int(x) for x in data.text.replace("\n", "").split(",") if x.strip() != ""]

lstLevels = []

for y in range(height):
    row = tiles[y * width:(y + 1) * width]
    lstLevels.append(row)

print(lstLevels)