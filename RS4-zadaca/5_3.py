import asyncio

TIMEOUT = 1.0

# Simulirani mrežni uvjeti: kamera -> (kašnjenje u s, brzina ili None ako baca iznimku)
UVJETI = {
    1: (0.2, 48),
    2: (2.0, 65),
    3: (0.1, None),
    4: (0.4, 52),
}

async def dohvati_brzinu(kamera_id):
    kasnjenje, brzina = UVJETI[kamera_id]
    await asyncio.sleep(kasnjenje)
    if brzina is None:
        raise ConnectionError("veza prekinuta")
    return brzina


async def obradi_ocitanje(kamera_id):
    #Vraća (kamera_id, brzina, razlog). Točno jedno od brzina i razlog je None.
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=TIMEOUT)
        return kamera_id, brzina, None
    except asyncio.TimeoutError:
        return kamera_id, None, f"istek vremena ({TIMEOUT} s)"
    except ConnectionError as e:
        return kamera_id, None, f"greška veze: {e}"


async def main():
    rezultati = await asyncio.gather(
        *(obradi_ocitanje(kamera_id) for kamera_id in UVJETI)
    )
    uspjesne = []
    for kamera_id, brzina, razlog in rezultati:
        if brzina is not None:
            print(f"Kamera {kamera_id}: {brzina} km/h")
            uspjesne.append(brzina)
        else:
            print(f"Kamera {kamera_id}: neuspjeh - {razlog}")
    print()
    if uspjesne:
        prosjek = sum(uspjesne) / len(uspjesne)
        print(f"Prosječna brzina ({len(uspjesne)} uspješna očitanja): {prosjek:.1f} km/h")
    else:
        print("Nema uspješnih očitanja, prosječnu brzinu nije moguće izračunati.") #Program će ovo ispisati ako sve četiri kamere zakasne


asyncio.run(main())