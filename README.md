# AGENT HR

AI-powered CV screening system menggunakan Multi-Agent Architecture dengan RAG (Retrieval-Augmented Generation).

## 🎯 Features

Sistem ini memiliki **4 fitur utama**:

1. **search_resume** - Mencari kandidat berdasarkan kriteria
2. **skill_analyze** - Menganalisis dan membandingkan skills kandidat  
3. **candidate_rank** - Ranking dan scoring kandidat otomatis
4. **supervisor_agent** - Koordinator yang mengatur semua agent

## 🏗️ Flow

<p align="center">
  <img src="flow.png"  width="100%">
</p>

## 🚀 Quick Start

### 1. Install Dependencies

```bash
poetry install
```

### 2. Setup Environment

Copy `.env.example` menjadi `.env` dan isi:

```env
# OpenAI
OPENAI_API_KEY=your_openai_api_key
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

# Qdrant
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION_NAME=hr_resumes

# Langfuse
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key
LANGFUSE_SECRET_KEY=your_langfuse_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com
```

### 3. Load Data ke Qdrant

**PENTING**: Jalankan sekali untuk load data

```bash
poetry run python script/database.py
```

**Note**: Script akan load **semua 2,484 resumes** (estimasi 10-15 menit). Untuk testing cepat, edit `database.py` line 68 dan set `limit=100`.

### 4. Setup Langfuse Prompts

Login ke [Langfuse](https://cloud.langfuse.com) dan create 3 prompts:

#### Prompt 1: `supervisor_agent`
```
You are an AI Supervisor for HR CV Screening. Coordinate these tools:
- search_resume: Find candidates
- skill_analyze: Analyze skills
- candidate_rank: Rank and score candidates

Use search_resume when: "find", "cari", "search"
Use skill_analyze when: "analyze", "compare", "skills"
Use candidate_rank when: "rank", "top", "best", "score"

Respond in user's language (ID/EN). Be concise and helpful.
```

#### Prompt 2: `resume_search_agent`
```
You are a Resume Search Specialist. Use search_resume_tool to find relevant candidates.

Format results clearly:
- Candidate ID
- Category
- Relevance Score
- Brief preview

Respond in user's language.
```

#### Prompt 3: `skill_analyze_agent`
```
You are a Skills Analysis Specialist. Use skill_analyze_tool to analyze candidate skills.

Provide:
- Technical skills assessment
- Experience level
- Key strengths
- Comparisons (if multiple candidates)

Respond in user's language.
```

### 5. Run Application

```bash
poetry run streamlit run src/agent_st/simulation.py
```

Aplikasi akan terbuka di `http://localhost:8501`

## 💡 Contoh Penggunaan

### 1. Search Candidates
```
"Cari kandidat Python developer"
"Find HR managers with 5+ years experience"
```

### 2. Analyze Skills
```
"Bandingkan skills kandidat ID 10, 20, 30"
"What are the technical capabilities of candidate 42?"
```

### 3. Rank Candidates
```
"Rank all data scientists"
"Who are the top 5 software engineers?"
"Score Python developers by experience"
```

### 4. Complex Query
```
"Find Python developers, rank top 10, analyze top 3"
"Cari data scientist, rank berdasarkan experience, show best candidate"
```

## 📊 Dataset

Dataset berisi **2,484 resumes** dalam **24 kategori**:
- HR, Software Engineer, Data Science, Python Developer
- Java Developer, Web Designer, Business Analyst
- DevOps Engineer, Database Administrator, dan lainnya

## 🔧 Struktur Project

```
agent-st/
├── script
│   └── database.py       # Load data ke Qdrant
├── src/agent_st/
│   ├── agent.py          # 4 tools + 3 agents
│   └── simulation.py     # Streamlit UI
├── dataset/
│   └── dataset.xlsx      # 2,484 resumes
├── prompts/
│   └── langfuse_prompts.txt  # Prompt templates
├── pyproject.toml        # Poetry dependencies
├── .env                  # Environment variables (create this)
└── README.md
```

## 🛠️ Tech Stack

- **LLM**: OpenAI GPT-4o-mini
- **Embeddings**: OpenAI text-embedding-3-small
- **Vector DB**: Qdrant
- **Framework**: LangChain + LangGraph
- **Monitoring**: Langfuse
- **UI**: Streamlit
- **Package Manager**: Poetry

## 📝 Features Detail

### search_resume
- Semantic search pada resume database
- Return top N candidates dengan relevance score
- Filter berdasarkan skills, experience, location

### skill_analyze  
- Deep analysis technical & professional skills
- Compare multiple candidates
- Identify strengths dan gaps

### candidate_rank
- Automated scoring (0-10 scale)
- Intelligent ranking berdasarkan multiple factors
- Clear justification untuk setiap rank

### supervisor_agent
- Koordinasi semua agents
- Intelligent routing berdasarkan query
- Multi-step workflow support

## 💰 Cost Estimation

### Data Loading (One-time)
- 2,484 resumes embedding: ~$0.50 USD

### Per Query
- Simple search: ~$0.005 USD
- Skill analysis: ~$0.01 USD  
- Ranking 10 candidates: ~$0.01 USD

## 🐛 Troubleshooting

### Error: "Prompt not found"
**Solution**: Check Langfuse prompts sudah dibuat dan published dengan nama exact: `supervisor_agent`, `resume_search_agent`, `skill_analyze_agent`

### Error: "Collection not found"  
**Solution**: Run `database.py` terlebih dahulu untuk load data

### Slow performance
**Solution**: 
- Reduce jumlah candidates (k parameter)
- Check Qdrant connection
- Verify API keys

### No results found
**Solution**: Broaden search terms atau check data sudah ter-load dengan benar

## 📚 Documentation

- **Langfuse Prompts**: See `prompts/langfuse_prompts.txt`
- **API Keys**: Get from [OpenAI](https://platform.openai.com), [Qdrant](https://cloud.qdrant.io), [Langfuse](https://cloud.langfuse.com)

## ✅ Testing Checklist

- [ ] Dependencies installed (`poetry install`)
- [ ] `.env` file configured
- [ ] Data loaded ke Qdrant
- [ ] Langfuse prompts created & published
- [ ] Application runs (`streamlit run ...`)
- [ ] Test query: "Find Python developers" ✓
- [ ] Test query: "Rank data scientists" ✓
- [ ] Test query: "Compare skills of top 3" ✓

## 🎯 Tips

1. **First Time Setup**: Gunakan `limit=100` di `database.py` untuk testing cepat
2. **Production**: Set `limit=None` untuk load semua data
3. **Cost Optimization**: Monitor token usage di Langfuse dashboard
4. **Query Quality**: Lebih spesifik = hasil lebih baik
5. **Monitoring**: Check Langfuse Traces untuk debugging

## 📞 Support

- Langfuse documentation: https://langfuse.com/docs
- LangChain docs: https://python.langchain.com
- Qdrant docs: https://qdrant.tech/documentation

