#!/usr/bin/env python3
"""Fetch only native minimap PNGs for the recovered 677 map IDs."""
from __future__ import annotations
import base64,csv,gzip,hashlib,io,json,zipfile,os,sys
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import requests
from PIL import Image

ROOT=Path(__file__).resolve().parent
IDS=json.loads(gzip.decompress(base64.b64decode("H4sIAAF/JmsC/13ZTZbjOg6E0b28cQ8yAFA/a+nT+99Gvyrb4nXW6CucEAIkSDMl/vefn8+/f/7zcOCC+81BX7/482wTb+JDfH7FP14LzUJzED+eeKg/1B/qD/W/eOAFH28OOUPOkDPkDDn//u/hghuehwuvwqvIU+Qp8tRXnvXmYk6KOalnXKHvoe+h76HvHx54wcfDIWfIGXKGnCFnyFnkKfIUeerJ47hCDUW8vuK7tqK2oraitqK2P3zAJ3zB9+bgG3yDb/ANvsE3+Abf4Bt8C9/Ct/AtfAvfwrfwLXwL3/r4NnPerKshPr/iBTc8D4dnw7Ph2fBsvp5d8LH56ct6agv7IuyLsC/Cvgj7Iqz/sP7D+g/rP6z/sObfMwfvPPPEQ53BN/gG3+BbPFuMsRhjMcZijPXs/Rcf8Alf8L05H9+mhqaGZizNWJqxNGNp5rCfXr/4gE/4gu/N1PbZpy/evkVtDc8XBy644YEX/Kl5mJ9hfoYe7f1SrNti3Rbrtli3ngXFeih+J+s5d17cDzf6+cUf372nmtqa2pramtqaPdWcNc1Z0+y1Zq81e63Za81ea86aZt81Z01z1vzhC82F5vrSNDzw9rrunef+kQMX3PDACz7gE77g+82hF6EXRbyY22J+Gk2j2fti6PXQ66HXQ6+HXg89Hfoy/B4Ov4HDWIaxzPN32h8uNP2LP/ohPr/irzyLZxf6xdm0Xm5wHm7i/RUvuOGBF3xsDjlDzpAz5Aw5Q86Qs8hZ5CxyFjmLnEXOMucJX/C9ufFtfBvfxrfxbXwb38a38W18B9/Bd/AdfAffwXfwHXwH38F34bvwXfgufBe+C9+F78J34bu277AOh3U4zzpcrO3F2l7Pb+yLC2544AUf8Alf8L05+Abf4Bt8g2/wDb7BN/gG38K38C18C9/Ct/AtfAvfwrfw7e1bzHnDu3cHPTro0Un8fH7HXlwPqy+44e11kfP+4sAF9xdnc4jHeG0uNIWm1DQ88IIP+IQv+N7c+Da+jW/j2/g2vo1v49v49vYd5mrBB3zCF/z5+2Fln7l/OF+ch5v4py8H5/XBeX1wXh+c1wdn9MHfXX85xAtueDYXefrhUE/wCl77vebgvebFAy/4eHORvxhv4VXUVtRWT79eHLjgfnihX+gX+gPNgeYkfsH35vx8ceCCGx54wQd8whd8b872Zd5SX7zrYQ4zXxx418y8hXnL+tI0PPCCD/iEL3iPi16EXvzLBTc88IIP+IQvePvS63x6fbI3T/bmyR482Ucn++jku8HJ38wvNl5wP7zQf+b/wvdi71+8c13Uc/E+dfE+dVHnRZ0v3ppBM2gGzUJjnetL0w8f6A/0B/oTzYnm/NI0PPCCD/iEL/jeHHyDb/ANvsE3+Abf4Bt88/ENPQ09DX0MfQy9C70L/Qr9Cj0KPQq9+JcDF9zwbD5/5MCvubo5R27GeDPGm3Pk5hy5OUduzpGbc+TFJ3zB9+Zs3/qRAxfc8MAL3jU0OZucTc4m56Af9IN+Hv0+H2/el19ccD8cNEETNIWm0BSaRtNoGs2gGTS7/mENDPUP9Q/172/ON+9B93MPlddfZk/8+BUvuOGBP308yXP94sAF9+agD/rXb0W43wn3I+FOJPvOLuG7ffhuH77bFzmLu57irqe46ynueoq7nuJ+p7jfKe536mefEW/+aJ6xNPU09bw4cG0uNPVozJnP3L64NgdN0ARNoTF/PZrCq39x4IIbHnjBf38ThjkZ7vXen+KIx3i9OTz7jHcY7zDGYYzDuIa7tuH+6y8X8X64efb+4sAFNzzw+6y5mIeLebi437zR3GhuNdwH3dwH3Xxvv/nefvOt+15fHLjgZ+w372I370E3fwfe5zv+v/8D6nS81L0fAAA=")))
OUT=ROOT/"output"
PNG_DIR=OUT/"minimap"
PNG_DIR.mkdir(parents=True,exist_ok=True)
SOURCES=[
 ("TMS","120"),("TMS","119"),("TMS","113"),("TMS","latest"),("TWMS","latest"),
 ("GMS","62"),("GMS","83"),("GMS","95"),("GMS","167"),("GMS","latest"),
 ("EMS","92"),("EMS","latest"),("KMS","latest"),("KMST","latest"),
 ("JMS","latest"),("CMS","latest"),("CMST","latest"),("SEA","latest"),("THMS","latest"),("DREAMMS","latest")
]
SESSION=requests.Session()
SESSION.headers.update({"User-Agent":"MapleForest-Minimap-Extractor/1.0"})

def fetch_one(mid):
    errors=[]
    for region,version in SOURCES:
        if region=="DREAMMS":
            url=f"https://api.dreamms.gg/api/GMS/latest/map/{int(mid)}/minimap?format=png"
            source_region="GMS-DreamMS"
        else:
            url=f"https://maplestory.io/api/{region}/{version}/map/{int(mid)}/minimap"
            source_region=region
        try:
            r=SESSION.get(url,timeout=(10,30))
            if r.status_code!=200:
                errors.append(f"{region}/{version}:{r.status_code}")
                continue
            raw=r.content
            if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                errors.append(f"{region}/{version}:not-png")
                continue
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                width,height=im.size
                if width<1 or height<1:
                    errors.append(f"{region}/{version}:empty")
                    continue
            (PNG_DIR/f"{mid}.png").write_bytes(raw)
            return {"map_id":mid,"status":"EXTRACTED","region":source_region,"version":version,
                    "width":width,"height":height,"bytes":len(raw),
                    "sha256":hashlib.sha256(raw).hexdigest(),"source_url":url,
                    "attempts_before_success":len(errors)}
        except Exception as e:
            errors.append(f"{region}/{version}:{type(e).__name__}")
    # Last-resort: read the original miniMap/canvas node directly from the WZ tree.
    # This endpoint returns the native Canvas PNG, not a rendered map.
    for region,version in [("TMS","120"),("TMS","119"),("TMS","113"),("GMS","83"),("GMS","62")]:
        wz_path=f"Map/Map{int(mid[0])}/{mid}.img/miniMap/canvas"
        url=f"https://maplestory.io/api/wz/img/{region}/{version}/{wz_path}"
        try:
            r=SESSION.get(url,timeout=(10,45))
            if r.status_code!=200:
                errors.append(f"WZ-{region}/{version}:{r.status_code}")
                continue
            raw=r.content
            if not raw.startswith(bytes([137,80,78,71,13,10,26,10])):
                errors.append(f"WZ-{region}/{version}:not-png")
                continue
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                width,height=im.size
                if width<1 or height<1:
                    errors.append(f"WZ-{region}/{version}:empty")
                    continue
            (PNG_DIR/f"{mid}.png").write_bytes(raw)
            return {"map_id":mid,"status":"EXTRACTED","region":f"{region}-WZ","version":version,
                    "width":width,"height":height,"bytes":len(raw),
                    "sha256":hashlib.sha256(raw).hexdigest(),"source_url":url,
                    "attempts_before_success":len(errors)}
        except Exception as e:
            errors.append(f"WZ-{region}/{version}:{type(e).__name__}")
    return {"map_id":mid,"status":"MISSING","region":"","version":"","width":0,"height":0,
            "bytes":0,"sha256":"","source_url":"","attempts_before_success":len(errors),
            "last_errors":";".join(errors[-8:])}


def extract_from_local_wz(rows):
    """Try native miniMap/canvas nodes in downloaded public legacy WZ archives."""
    data_dir=os.environ.get("WZ_DATA_DIR")
    parser_dir=os.environ.get("WZ_PARSER_DIR")
    if not data_dir or not parser_dir or not Path(data_dir).exists() or not Path(parser_dir).exists():
        return
    sys.path.insert(0,parser_dir)
    try:
        from wzpy import WzFile
        from wzpy.canvas import decode_canvas
    except Exception as e:
        print(f"WZ parser import failed: {e}",flush=True)
        return
    missing={r["map_id"]:r for r in rows if r["status"]=="MISSING"}
    archives=[]
    for p in Path(data_dir).rglob("*"):
        if p.is_file() and p.name.lower() in ("map.wz","map001.wz","map002.wz","map2.wz"):
            archives.append(p)
    print(f"local WZ archives found={len(archives)} missing_targets={len(missing)}",flush=True)
    # Try GMS first, then the classic zero-IV key used by some older regional clients.
    for archive in archives:
        archive_hint=str(archive).lower()
        if "gms" in archive_hint or "83" in archive_hint:
            region="GMS"
        elif "tms" in archive_hint or "113" in archive_hint:
            # TMS v113 WZ encryption follows the EMS IV, not the BMS zero-IV.
            region="EMS"
        else:
            region="BMS"
        try:
            with WzFile.open(str(archive),region=region) as wz:
                # Build a basename index from the actual parsed tree. WZ roots
                # differ between clients (Map0/ vs Map/Map0/), so don't assume
                # one fixed root path for every archive.
                image_index={}
                for image_path,img_node in wz.root.walk_images():
                    base=image_path.rsplit("/",1)[-1]
                    if base.lower().endswith(".img"):
                        image_index.setdefault(base[:-4],img_node)
                matched=[mid for mid in missing if mid in image_index]
                print(f"WZ archive {archive.name}: indexed={len(image_index)} target_matches={len(matched)}",flush=True)
                for mid in list(missing):
                    img=image_index.get(mid)
                    if img is None:
                        continue
                    row=missing[mid]
                    try:
                        canvas=img.get("miniMap/canvas")
                        if canvas is None or not getattr(canvas,"has_pixels",lambda:False)():
                            continue
                        bitmap=decode_canvas(canvas,region=region)
                        buf=io.BytesIO()
                        bitmap.save(buf,format="PNG")
                        raw=buf.getvalue()
                        if not raw.startswith(bytes([137,80,78,71,13,10,26,10])):
                            continue
                        with Image.open(io.BytesIO(raw)) as im:
                            im.load(); width,height=im.size
                        (PNG_DIR/f"{mid}.png").write_bytes(raw)
                        row.update({"status":"EXTRACTED","region":f"{region}-WZ-archive","version":archive.name,
                            "width":width,"height":height,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
                            "source_url":f"public WZ archive: {archive.name}","attempts_before_success":row.get("attempts_before_success",0)+1,
                            "last_errors":""})
                        del missing[mid]
                    except Exception as e:
                        row["last_errors"]=(row.get("last_errors","")+";WZ-archive:"+type(e).__name__).strip(";")
            print(f"WZ archive {archive.name}: remaining={len(missing)}",flush=True)
            if not missing:
                break
        except Exception as e:
            print(f"WZ archive parse failed {archive}: {type(e).__name__}: {e}",flush=True)


    # Some v113 server WZ bundles ship loose .img files rather than Map.wz.
    # Decode only exact requested map IMG files and export their native minimap canvas.
    try:
        from wzpy.wz_image import WzImage
        from wzpy.crypto import WzKey
    except Exception as e:
        print(f"loose IMG parser import failed: {e}",flush=True)
        return
    loose_root=Path(data_dir)/"tms113server"
    loose_count=0
    img_index={}
    if loose_root.exists():
        # Walk the 15k-file server archive once, not once per missing map ID.
        for img_file in loose_root.rglob("*.img"):
            img_index.setdefault(img_file.stem,[]).append(img_file)
        print(f"loose IMG files indexed={sum(len(v) for v in img_index.values())}",flush=True)
        for mid,row in list(missing.items()):
            candidates=img_index.get(mid,[])
            for img_file in candidates:
                try:
                    region="EMS" if "tms" in str(img_file).lower() or "113" in str(img_file).lower() else "GMS"
                    img=WzImage.from_bytes(img_file.read_bytes(),key=WzKey.for_region(region),name=img_file.name)
                    canvas=img.get("miniMap/canvas")
                    if canvas is None or not getattr(canvas,"has_pixels",lambda:False)():
                        continue
                    bitmap=decode_canvas(canvas,region=region)
                    buf=io.BytesIO()
                    bitmap.save(buf,format="PNG")
                    raw=buf.getvalue()
                    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                        continue
                    with Image.open(io.BytesIO(raw)) as im:
                        im.load(); width,height=im.size
                    (PNG_DIR/f"{mid}.png").write_bytes(raw)
                    row.update({"status":"EXTRACTED","region":f"{region}-loose-IMG","version":img_file.name,
                        "width":width,"height":height,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
                        "source_url":f"public WZ server archive: {img_file.name}",
                        "attempts_before_success":row.get("attempts_before_success",0)+1,"last_errors":""})
                    del missing[mid]
                    loose_count+=1
                    break
                except Exception as e:
                    row["last_errors"]=(row.get("last_errors","")+f";loose-IMG:{type(e).__name__}").strip(";")
    print(f"loose map IMG extracted={loose_count} remaining={len(missing)}",flush=True)

def main():
    OUT.mkdir(exist_ok=True)
    rows=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(fetch_one,mid) for mid in IDS]
        for i,f in enumerate(as_completed(futures),1):
            rows.append(f.result())
            if i%25==0 or i==len(IDS):
                ok=sum(x["status"]=="EXTRACTED" for x in rows)
                print(f"progress {i}/{len(IDS)} extracted={ok} missing={i-ok}",flush=True)
    extract_from_local_wz(rows)
    rows.sort(key=lambda x:x["map_id"])
    with (OUT/"manifest.csv").open("w",newline="",encoding="utf-8-sig") as f:
        fields=list(dict.fromkeys(k for row in rows for k in row.keys()))
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    summary={"target_count":len(IDS),"extracted_count":sum(x["status"]=="EXTRACTED" for x in rows),
             "missing_count":sum(x["status"]=="MISSING" for x in rows),
             "sources_tried":[f"{r}/{v}" for r,v in SOURCES],
             "policy":"Only verified PNG payloads from the minimap endpoint; no renders, icons, screenshots, or redraws."}
    (OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    archive=ROOT/"mapleforest_677_original_minimaps.zip"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(PNG_DIR.glob("*.png")): z.write(p,f"minimap/{p.name}")
        z.write(OUT/"manifest.csv","manifest.csv");z.write(OUT/"summary.json","summary.json")
    print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=="__main__": main()
