# Kasus 3: Custom tool untuk analisis data CSV
# Jalankan: uv run kasus3_analisis_nilai.py
# Butuh file nilai.csv (kolom: nama,kelas,matematika,sains,coding) di folder yang sama.
import os
from pathlib import Path
from typing import Type

import pandas as pd
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import BaseTool

load_dotenv()


class CsvInput(BaseModel):
    path: str = Field(description="Path file CSV nilai siswa")


class RingkasNilaiTool(BaseTool):
    name: str = "ringkas_nilai_csv"
    description: str = (
        "Membaca CSV nilai siswa dan mengembalikan rata-rata per mapel, "
        "per kelas, serta 5 siswa dengan rata-rata terendah."
    )
    args_schema: Type[BaseModel] = CsvInput

    def _run(self, path: str) -> str:
        df = pd.read_csv(path)
        mapel = ["matematika", "sains", "coding"]
        df["rata"] = df[mapel].mean(axis=1)
        out = [
            "Rata-rata per mapel:",
            df[mapel].mean().round(1).to_string(),
            "",
            "Rata-rata per kelas:",
            df.groupby("kelas")[mapel].mean().round(1).to_string(),
            "",
            "5 siswa terendah:",
            df.nsmallest(5, "rata")[["nama", "kelas", "rata"]]
            .round(1)
            .to_string(index=False),
        ]
        return "\n".join(out)


llm = LLM(model=os.getenv("MODEL", "openai/gpt-4o-mini"), temperature=0)

analis = Agent(
    role="Analis Data Pendidikan",
    goal="Mengidentifikasi mapel dan kelas yang butuh intervensi berdasarkan data",
    backstory="Hanya menyimpulkan dari angka yang dikembalikan tool, tidak menebak.",
    tools=[RingkasNilaiTool()],
    llm=llm,
)

pembina = Agent(
    role="Konsultan Pembelajaran",
    goal="Mengubah temuan data menjadi rekomendasi tindakan untuk guru",
    backstory="Pendamping guru yang memberi saran praktis dan terukur.",
    llm=llm,
)

t_analisis = Task(
    description="Gunakan tool untuk menganalisis {file_csv}, lalu tulis temuan utama.",
    expected_output="5 temuan berisi angka konkret dari data.",
    agent=analis,
)

t_rekom = Task(
    description="Susun 5 rekomendasi tindak lanjut untuk guru berdasarkan temuan.",
    expected_output="Daftar 5 rekomendasi, masing-masing dengan target dan cara mengukurnya.",
    agent=pembina,
    context=[t_analisis],
    output_file="output/rekomendasi_nilai.md",
)

crew = Crew(
    agents=[analis, pembina],
    tasks=[t_analisis, t_rekom],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    csv_path = str(Path(__file__).parent / "nilai.csv")
    hasil = crew.kickoff(inputs={"file_csv": csv_path})
    print("\n===== HASIL =====\n")
    print(hasil.raw)
    print("\nTersimpan di output/rekomendasi_nilai.md")
