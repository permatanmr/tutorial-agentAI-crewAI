# Kasus 4: Hierarchical process untuk proposal program CSR
# Jalankan: uv run kasus4_proposal_csr.py
# Catatan: mode hierarchical memanggil LLM lebih banyak (manager ikut bekerja),
# jadi biayanya lebih tinggi daripada sequential.
import os

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

model_agen = os.getenv("MODEL", "openai/gpt-4o-mini")
model_manager = os.getenv("MANAGER_MODEL", model_agen)  # sebaiknya model yang lebih kuat

llm = LLM(model=model_agen, temperature=0.3)
manager_llm = LLM(model=model_manager, temperature=0.1)

tools = []
if os.getenv("SERPER_API_KEY"):
    from crewai_tools import SerperDevTool

    tools = [SerperDevTool()]

analis = Agent(
    role="Analis Kebutuhan Komunitas",
    goal="Merumuskan masalah, sasaran, dan data pendukung untuk {program}",
    backstory="Peneliti sosial yang menyusun latar belakang berbasis data.",
    tools=tools,
    llm=llm,
    allow_delegation=False,
)
perancang = Agent(
    role="Perancang Program",
    goal="Merancang kegiatan, tahapan, dan indikator keberhasilan yang realistis",
    backstory="Manajer program CSR yang paham logframe dan SDGs.",
    llm=llm,
    allow_delegation=False,
)
anggaran = Agent(
    role="Penyusun Anggaran",
    goal="Menyusun RAB yang konsisten dengan kegiatan dan durasi program",
    backstory="Teliti terhadap satuan, volume, dan total biaya.",
    llm=llm,
    allow_delegation=False,
)

# Pada mode hierarchical, task TIDAK diberi agent: manager yang memilih.
t_kebutuhan = Task(
    description="Susun latar belakang dan analisis masalah untuk {program} di {lokasi}.",
    expected_output="Latar belakang 3 paragraf dengan 3 data pendukung bersumber.",
)
t_program = Task(
    description="Rancang tujuan, kegiatan per tahap, dan indikator untuk {program}, durasi {durasi}.",
    expected_output="Tabel kegiatan per bulan beserta indikator hasil.",
)
t_rab = Task(
    description="Susun RAB berdasarkan kegiatan, pastikan total dan rincian cocok.",
    expected_output="Tabel RAB: komponen, volume, satuan, harga, total.",
)
t_final = Task(
    description="Gabungkan semua bagian menjadi proposal utuh dan periksa konsistensi.",
    expected_output="Proposal markdown lengkap dengan ringkasan eksekutif.",
    output_file="output/proposal_csr.md",
)

crew = Crew(
    agents=[analis, perancang, anggaran],
    tasks=[t_kebutuhan, t_program, t_rab, t_final],
    process=Process.hierarchical,
    manager_llm=manager_llm,
    verbose=True,
)

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    hasil = crew.kickoff(
        inputs={
            "program": "Smart composter dan bank sampah digital",
            "lokasi": "Tangerang Selatan",
            "durasi": "6 bulan",
        }
    )
    print("\nTersimpan di output/proposal_csr.md")
    print("Angka RAB tetap perlu diperiksa manusia sebelum dipakai.")
