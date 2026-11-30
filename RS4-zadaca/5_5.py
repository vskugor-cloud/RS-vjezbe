import asyncio
import time

TIMEOUT = 0.3
MAX_POKUSAJA = 3
POCETNA_ODGODA = 0.5
BRZINA = 54

async def dohvati_brzinu(pokusaj, trajanja):
    await asyncio.sleep(trajanja[pokusaj - 1])
    return BRZINA

async def dohvati_s_ponavljanjem(trajanja):
    odgoda = POCETNA_ODGODA
    cekanja = 0
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        try:
            brzina = await asyncio.wait_for(
                dohvati_brzinu(pokusaj, trajanja), timeout=TIMEOUT
            )
            print(f"Pokušaj {pokusaj}: uspjeh ({brzina} km/h)")
            return brzina, pokusaj, cekanja
        except asyncio.TimeoutError:
            print(f"Pokušaj {pokusaj}: istek vremena ({TIMEOUT} s)")
            if pokusaj < MAX_POKUSAJA:
                print(f"  čekam {odgoda} s prije sljedećeg pokušaja")
                await asyncio.sleep(odgoda)
                cekanja += 1
                odgoda *= 2
    print("Neuspjeh: svi pokušaji istekli")
    return None, MAX_POKUSAJA, cekanja

async def main():
    slucajevi = [
        ("Slučaj 1: trajanja 0.8 / 0.6 / 0.1 s", [0.8, 0.6, 0.1]), # u oba slučaja klijent je poslao 3 zahtjeva i čekao 2 puta između pokušaja, čekanje je uvijek za jedno manje od pokušaja jer se ne čeka nakon posljednjeg
        ("Slučaj 2: trajanja 0.8 / 0.6 / 0.8 s", [0.8, 0.6, 0.8]),
    ]
    for naziv, trajanja in slucajevi:
        print(f"\n=== {naziv} ===")
        pocetak = time.perf_counter()
        brzina, zahtjeva, cekanja = await dohvati_s_ponavljanjem(trajanja)
        ukupno = time.perf_counter() - pocetak
        print(f"Poslano zahtjeva: {zahtjeva}, čekanja između pokušaja: {cekanja}")
        print(f"Ukupno trajanje: {ukupno:.2f} s")

asyncio.run(main())