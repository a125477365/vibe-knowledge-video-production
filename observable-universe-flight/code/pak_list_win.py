import zipfile, sys
z = zipfile.ZipFile(r'<STEAM_LIBRARY>\steamapps\common\SpaceEngine\data\catalogs\Catalogs.pak')
names = z.namelist()
print(len(names))
for n in names:
    ln = n.lower()
    if 'planet' in ln or 'solar' in ln:
        print(n)
if len(sys.argv) > 1:
    data = z.read(sys.argv[1]).decode('utf-8', 'replace')
    print(data[:20000])
