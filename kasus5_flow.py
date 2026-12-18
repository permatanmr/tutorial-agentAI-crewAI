# Kasus 5: Flow dengan state dan router
# Jalankan: uv run kasus5_flow.py
import os

from dotenv import load_dotenv
from pydantic import BaseModel
from crewai import Agent, Task, Crew, Process, LLM
from crewai.flow.flow import Flow, listen, router, start

load_dotenv()

llm = LLM(model=os.getenv("MODEL", "openai/gpt-4o-mini"), temperature=0.2)


def crew_satu_agen(role, goal, deskripsi, output):
    agen = Agent(role=role, goal=goal, backstory=f"Spesialis {role}.", llm=llm)
    tugas = Task(description=deskripsi, expected_output=output, agent=agen)
    return Crew(agents=[agen], tasks=[tugas], process=Process.sequential)


class PermintaanState(BaseModel):
    permintaan: str = ""
    jenis: str = ""
    hasil: str = ""


class AlurPermintaan(Flow[PermintaanState]):
    @start()
    def klasifikasi(self):
        c = crew_satu_agen(
            "Klasifikator",
            "Menentukan jenis permintaan",
            "Klasifikasikan permintaan ini sebagai RISET atau KONTEN. "
            "Jawab hanya satu kata. Permintaan: {permintaan}",
            "Satu kata: RISET atau KONTEN",
        )
        out = c.kickoff(inputs={"permintaan": self.state.permintaan})
        self.state.jenis = out.raw.strip().upper()

    @router(klasifikasi)
    def arahkan(self):
        return "riset" if "RISET" in self.state.jenis else "konten"

    @listen("riset")
    def jalankan_riset(self):
        c = crew_satu_agen(
            "Analis Riset",
            "Membuat ringkasan riset terstruktur",
            "Buat ringkasan riset 5 poin untuk: {permintaan}",
            "5 poin ringkas",
        )
        self.state.hasil = c.kickoff(inputs={"permintaan": self.state.permintaan}).raw

    @listen("konten")
    def jalankan_konten(self):
        c = crew_satu_agen(
            "Penulis Konten",
            "Menulis konten siap pakai",
            "Tulis draf konten untuk: {permintaan}",
            "Draf 200-300 kata",
        )
        self.state.hasil = c.kickoff(inputs={"permintaan": self.state.permintaan}).raw


if __name__ == "__main__":
    alur = AlurPermintaan()
    alur.kickoff(
        inputs={"permintaan": "Tulis caption Instagram untuk lomba coding sekolah"}
    )
    print("\nJenis permintaan:", alur.state.jenis)
    print("\n===== HASIL =====\n")
    print(alur.state.hasil)
