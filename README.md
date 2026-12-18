# Tutorial CrewAI: 5 Studi Kasus

Lima skrip mandiri yang bisa langsung dijalankan.

| File | Kasus | Konsep |
| --- | --- | --- |
| `kasus1_artikel.py` | Riset dan penulisan artikel | Agent, Task, Process.sequential, tool web search |
| `kasus2_rpp.py` | Perencana materi ajar | Output terstruktur (`output_pydantic`) |
| `kasus3_analisis_nilai.py` | Analisis nilai siswa dari CSV | Custom tool (`BaseTool`) |
| `kasus4_proposal_csr.py` | Proposal program CSR | Process.hierarchical + manager |
| `kasus5_flow.py` | Router permintaan | Flow, state, `@router` |

## Persiapan

1. Pasang `uv` (lihat https://docs.astral.sh/uv/) lalu, di folder ini:

   ```bash
   uv venv
   uv pip install -r requirements.txt
   ```

   Tanpa uv: `python -m venv .venv`, aktifkan, lalu `pip install -r requirements.txt`.

2. Salin `.env.example` menjadi `.env` dan isi kunci API.
   - Kunci OpenAI: platform.openai.com
   - Kunci Anthropic: platform.claude.com, menu Settings > API keys
   - Kunci Serper (opsional): serper.dev

3. Atur `MODEL` di `.env` sesuai penyedia yang kuncinya Anda isi.

## Menjalankan

```bash
uv run kasus1_artikel.py
uv run kasus2_rpp.py
uv run kasus3_analisis_nilai.py
uv run kasus4_proposal_csr.py
uv run kasus5_flow.py
```

Hasil file ada di folder `output/`. Mulai dari Kasus 1; Kasus 4 paling mahal
karena manager ikut memanggil model.

## Catatan

- Tanpa `SERPER_API_KEY`, Kasus 1 dan 4 tetap jalan, tetapi tanpa pencarian web
  sehingga sumber bisa kurang akurat.
- Data siswa di `nilai.csv` hanya contoh fiktif.
- Kode ditulis untuk API CrewAI yang umum (Agent, Task, Crew, Flow, BaseTool).
  Jika versi Anda berbeda, cocokkan dengan https://docs.crewai.com.
# tutorial-agentAI-crewAI
