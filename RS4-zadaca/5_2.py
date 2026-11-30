import asyncio
import aiohttp

URL = "https://catfact.ninja/fact"

async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get(URL) as odgovor:
        odgovor.raise_for_status()
        podaci = await odgovor.json()
    tekst = podaci["fact"]
    duljina = podaci["length"]
    print(f"Zahtjev {broj_zahtjeva}: odgovor primljen")
    return broj_zahtjeva, tekst, duljina

async def main():
    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_cinjenicu(klijent, i) for i in range(1, 6))
        )
    broj, tekst, duljina = max(rezultati, key=lambda r: r[2])
    print()
    print(f"Najdulja činjenica: {tekst}")
    print(f"Duljina: {duljina}")
    print(f"Dohvaćena zahtjevom broj: {broj}")

asyncio.run(main())