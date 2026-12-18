# Kasus 2: Perencana materi ajar dengan output terstruktur (output_pydantic)
# Jalankan: uv run kasus2_rpp.py
import json
import os
from typing import List

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

llm = LLM(model=os.getenv("MODEL", "openai/gpt-4o-mini"), temperature=0.2)


class Pertemuan(BaseModel):
    nomor: int
    judul: str
    tujuan: str
    aktivitas: List[str]
    asesmen: str


class RencanaPembelajaran(BaseModel):
    mata_pelajaran: str
    jenjang: str
    pertemuan: List[Pertemuan] = Field(min_length=4)


perancang = Agent(
    role="Perancang Kurikulum Coding",
    goal="Menyusun rencana pembelajaran coding yang bertahap dan bisa diukur",
    backstory="Praktisi pendidikan teknologi yang terbiasa mengajar anak SD-SMA.",
    llm=llm,
)

reviewer = Agent(
    role="Reviewer Pedagogi",
    goal="Memastikan rencana sesuai jenjang, urut, dan punya asesmen yang jelas",
    backstory="Guru senior yang teliti terhadap beban kognitif siswa.",
    llm=llm,
)

t_susun = Task(
    description="Susun rencana {jumlah} pertemuan tentang {materi} untuk {jenjang}.",
    expected_output="Draf rencana pembelajaran per pertemuan.",
    agent=perancang,
)

t_review = Task(
    description="Review draf, perbaiki urutan dan asesmen yang lemah, lalu finalkan.",
    expected_output="Rencana pembelajaran final sesuai skema yang diminta.",
    agent=reviewer,
    context=[t_susun],
    output_pydantic=RencanaPembelajaran,  # hanya di task terakhir
)

crew = Crew(
    agents=[perancang, reviewer],
    tasks=[t_susun, t_review],
    process=Process.sequential,
)

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    hasil = crew.kickoff(
        inputs={
            "jumlah": 6,
            "materi": "Scratch: perulangan dan kondisi",
            "jenjang": "kelas 4 SD",
        }
    )

    rencana = hasil.pydantic  # objek RencanaPembelajaran
    for p in rencana.pertemuan:
        print(p.nomor, p.judul)

    with open("output/rencana.json", "w", encoding="utf-8") as f:
        json.dump(rencana.model_dump(), f, ensure_ascii=False, indent=2)
    print("\nTersimpan di output/rencana.json")
