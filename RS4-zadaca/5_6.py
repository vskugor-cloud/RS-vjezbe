import asyncio
import time
import aiohttp

URL = "https://catfact.ninja/fact"
BROJ_ZAHTJEVA = 8
MAX_ISTOVREMENO = 3
TIMEOUT = 2.0
MAX_POKUSAJA = 3
ODGODE = [0.5, 1.0] 

SIMULACIJA = False 

class PrivremenaGreska(Exception):
    """503: vrijedi ponoviti."""

class TrajnaGreska(Exception):
    """Ostali neuspješni HTTP statusi: bez ponavljanja."""

async def simuliraj(broj_zahtjeva, pokusaj):
    if broj_zahtjeva == 2 and pokusaj == 1:
        await asyncio.sleep(3.0)
    elif broj_zahtjeva == 5:
        await asyncio.sleep(0.1)
        raise PrivremenaGreska("503 Service Unavailable")
    else:
        await asyncio.sleep(0.2)
    return f"Simulirana činjenica {broj_zahtjeva}"

async def dohvati_cinjenicu(klijent, broj_zahtjeva, pokusaj):
    if SIMULACIJA:
        return await simuliraj(broj_zahtjeva, pokusaj)
    async with klijent.get(URL) as odgovor:
        if odgovor.status == 503:
            raise PrivremenaGreska("503 Service Unavailable")
        if not odgovor.ok:
            raise TrajnaGreska(f"HTTP {odgovor.status}")
        podaci = await odgovor.json()
    return podaci["fact"]

async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):
    razlog = None
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        try:
            async with semafor:
                cinjenica = await asyncio.wait_for(
                    dohvati_cinjenicu(klijent, broj_zahtjeva, pokusaj),
                    timeout=TIMEOUT,
                )
            return broj_zahtjeva, pokusaj, cinjenica, None
        except asyncio.TimeoutError:
            razlog = f"istek vremena ({TIMEOUT} s)"
        except PrivremenaGreska as e:
            razlog = str(e)
        except (TrajnaGreska, aiohttp.ClientError) as e:
            return broj_zahtjeva, pokusaj, None, str(e)
        if pokusaj < MAX_POKUSAJA:
            await asyncio.sleep(ODGODE[pokusaj - 1])

    return broj_zahtjeva, MAX_POKUSAJA, None, f"{razlog}, iscrpljeno {MAX_POKUSAJA} pokušaja"

async def main():
    semafor = asyncio.Semaphore(MAX_ISTOVREMENO)
    pocetak = time.perf_counter()
    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_s_ponavljanjem(klijent, i, semafor)
              for i in range(1, BROJ_ZAHTJEVA + 1))
        )
    trajanje = time.perf_counter() - pocetak
    for broj, pokusaja, cinjenica, razlog in rezultati:
        if cinjenica is not None:
            print(f"Zahtjev {broj} ({pokusaja} pokušaja): {cinjenica}")
        else:
            print(f"Zahtjev {broj} ({pokusaja} pokušaja): NEUSPJEH - {razlog}")
    dohvaceno = sum(1 for r in rezultati if r[2] is not None)
    neuspjelo = len(rezultati) - dohvaceno
    ukupno_pokusaja = sum(r[1] for r in rezultati)
    print()
    print(f"Dohvaćeno činjenica: {dohvaceno}")
    print(f"Neuspješnih zahtjeva: {neuspjelo}")
    print(f"Ukupno pokušaja: {ukupno_pokusaja}")
    print(f"Ukupno trajanje: {trajanje:.2f} s")

asyncio.run(main())