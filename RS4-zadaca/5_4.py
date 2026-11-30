import asyncio
import time

BROJ_ZAHTJEVA = 8
TRAJANJE_OBRADE = 1.0

aktivni = 0
najvise_aktivnih = 0

async def obradi_zahtjev(broj_zahtjeva, semafor):
    global aktivni, najvise_aktivnih
    async with semafor:
        aktivni += 1
        najvise_aktivnih = max(najvise_aktivnih, aktivni)
        print(f"Zahtjev {broj_zahtjeva}: obrada počinje (aktivnih: {aktivni})")
        await asyncio.sleep(TRAJANJE_OBRADE)
        aktivni -= 1
        print(f"Zahtjev {broj_zahtjeva}: obrada završena")

async def pokreni(ogranicenje):
    global aktivni, najvise_aktivnih
    aktivni = 0
    najvise_aktivnih = 0

    semafor = asyncio.Semaphore(ogranicenje)
    pocetak = time.perf_counter()
    await asyncio.gather(
        *(obradi_zahtjev(i, semafor) for i in range(1, BROJ_ZAHTJEVA + 1))
    )
    trajanje = time.perf_counter() - pocetak
    return najvise_aktivnih, trajanje

async def main():
    for ogranicenje in (3, 4): # 8 / 3 =  oko 3 vala, 3 * 1 = oko 3 sekundi, 8 / 4 = oko 2 vala, 2 * 1 = 2s
        print(f"\n=== Ograničenje: {ogranicenje} ===")
        najvise, trajanje = await pokreni(ogranicenje)
        print(f"Najveći broj aktivnih zahtjeva: {najvise}")
        print(f"Ukupno trajanje: {trajanje:.2f} s")

asyncio.run(main()) #trajanje svakog izvođenja je (broj zahtjeva / broj ograničenje) * broj trajanja obrade 