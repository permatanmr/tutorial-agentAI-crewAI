# Kasus 1: Riset dan penulisan artikel (Process.sequential)
# Jalankan: uv run kasus1_artikel.py   (atau: python kasus1_artikel.py)
import os

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

# Model dipilih lewat variabel MODEL di .env, contoh:
#   MODEL=openai/gpt-4o-mini
#   MODEL=anthropic/<nama-model-claude>
llm = LLM(model=os.getenv("MODEL", "openai/gpt-4o-mini"), temperature=0.3)

# Pencarian web hanya dipakai bila SERPER_API_KEY tersedia.
tools = []
if os.getenv("SERPER_API_KEY"):
    from crewai_tools import SerperDevTool

    tools = [SerperDevTool()]
else:
    print("Peringatan: SERPER_API_KEY kosong, peneliti bekerja tanpa pencarian web.")

peneliti = Agent(
    role="Peneliti Senior {topik}",
    goal="Menemukan perkembangan terbaru dan data kredibel tentang {topik}",
    backstory="Analis berpengalaman yang selalu memeriksa sumber dan mencatat URL-nya.",
    tools=tools,
    llm=llm,
    verbose=True,
)

penulis = Agent(
    role="Penulis Konten Edukasi",
    goal="Menulis artikel jelas dan akurat untuk pembaca awam tentang {topik}",
    backstory="Penulis yang mengubah temuan teknis menjadi bahasa yang mudah dipahami.",
    llm=llm,
    verbose=True,
)

tugas_riset = Task(
    description="Cari 8 temuan terbaru tentang {topik}. Sertakan angka dan sumber.",
    expected_output="Daftar 8 poin, tiap poin berisi temuan, angka kunci, dan URL sumber.",
    agent=peneliti,
)

tugas_tulis = Task(
    description="Tulis artikel 600-800 kata dalam Bahasa Indonesia berdasarkan hasil riset.",
    expected_output="Artikel markdown dengan judul, 3 subjudul, dan daftar sumber di akhir.",
    agent=penulis,
    context=[tugas_riset],
    output_file="output/artikel.md",
)

crew = Crew(
    agents=[peneliti, penulis],
    tasks=[tugas_riset, tugas_tulis],  # urutan task = urutan eksekusi
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    hasil = crew.kickoff(inputs={"topik": "AI di pendidikan dasar Indonesia"})
    print("\n===== HASIL =====\n")
    print(hasil.raw)
    print("\nTersimpan di output/artikel.md")
