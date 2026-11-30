import asyncio
import time

async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Kamera {kamera_id}: zahtjev poslan")
    await asyncio.sleep(trajanje)
    print(f"Kamera {kamera_id}: odgovor primljen")
    return kamera_id

async def main():
    kamere = [(1, 3), (2, 1), (3, 2)]
    print("=== Sekvencijalno ===") #svaki await čeka da zahtjev završi prije nego što pošalje poruku ponovno (sljedeći), kamere čekaju jedna iza druge, pa ide 3 sekunde, pa 1 pa 2 što rezultira oko 6 sekundi
    pocetak = time.perf_counter()
    rezultati = []
    for kamera_id, trajanje in kamere:
        rezultati.append(await posalji_zahtjev(kamera_id, trajanje))
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {kraj - pocetak:.2f} s\n")

    print("=== Konkurentno (gather) ===") #sva tri zahtjeva se pokrenu odmah, dok jedan čeka sleep, petlja prelazi na drugu korutinu, pa izvršavanje traje onoliko dugo koliko traje najdulji dohvat (oko 3 sekundi) 
    pocetak = time.perf_counter()
    rezultati = await asyncio.gather(
        *(posalji_zahtjev(kamera_id, trajanje) for kamera_id, trajanje in kamere)
    )
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati}")
    print(f"Trajanje: {kraj - pocetak:.2f} s")

asyncio.run(main())