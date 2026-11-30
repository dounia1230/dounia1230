<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="./assets/ascii-hero-dark.png" />
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/ascii-hero-light.png" />
  <source media="(prefers-color-scheme: dark)" srcset="./assets/ascii-hero-dark.gif" />
  <img src="./assets/ascii-hero-light.gif" width="100%" alt="Dounia Ouakil, AI and Data Science engineering student at EMSI, Casablanca, Morocco. Beside the name, Saturn is drawn in animated text characters." />
</picture>

I'm a final-year engineering student in Artificial Intelligence & Data Science at EMSI Casablanca. I build LLM agents and RAG systems that work with real documents and connect to business software. I care about answers that cite their sources, outputs with a fixed structure, and measuring how well a system actually works.

More on my [portfolio](https://dounia-portfolio.vercel.app/). You can reach me on [LinkedIn](https://www.linkedin.com/in/dounia-ouakil) or by [email](mailto:contact.douniaouakil@gmail.com).

## Projects

### [Technical Document Intelligence](https://github.com/dounia1230/MaintiDoc)

A local assistant for maintenance manuals. It answers technical questions with the files and pages it used, describes the manuals' figures with a local vision-language model, and finds a figure from a photo with CLIP. LangGraph routes each request to a document agent or a warranty agent, and an MCP server exposes indexing and document questions. It is a prototype; the repository separates what is built from what is planned.

`Python` `LangGraph` `Qdrant` `BGE-M3` `CLIP` `Ollama` `MCP` `Streamlit`

### [Receipt Studio](https://github.com/dounia1230/ocr-information-extraction)

Extracts company, date, address and total from receipt photos and scanned PDFs, locally, and exports Pydantic-validated JSON. It compares a Regex baseline, a TF-IDF + SVM classifier and an optional GPU LayoutLMv3 extractor, with Tesseract or PaddleOCR, through a Streamlit app or a CLI.

| Pipeline | Average field F1 |
| :-- | --: |
| Tesseract + general SVM | 42.61% |
| Tesseract + LayoutLMv3 | 44.77% |
| PaddleOCR + LayoutLMv3 | **66.44%** |

Measured on the same 816 held-out receipts (344 SROIE, 472 WildReceipt).

`Python` `LayoutLMv3` `PaddleOCR` `Tesseract` `Scikit-learn` `Pydantic` `Streamlit`

### [Real-time fraud detection](https://github.com/dounia1230/real-time-fraud-detection-IEEE-CIS-)

Fraud modelling on 590,540 IEEE-CIS transactions, with class-imbalance handling and SHAP explanations. An optional serving stack connects Kafka, FastAPI and Streamlit.

`Python` `Kafka` `XGBoost` `SHAP` `FastAPI` `Streamlit`

### [Moroccan job market](https://github.com/dounia1230/Jobs-Tracker)

Automated job-posting collection and a Bronze, Silver and Gold data pipeline, orchestrated with Airflow and feeding Metabase dashboards.

`Python` `Kafka` `Airflow` `MinIO` `PostgreSQL` `Metabase`

The rest of my work is in [my repositories](https://github.com/dounia1230?tab=repositories).

## Tools

| Area | Tools |
| :-- | :-- |
| LLMs & agents | RAG (text and multimodal), LangGraph, LangChain, MCP, Qdrant, pgvector, Ollama, llama.cpp, NLP, Transformers |
| Programming & data | Python, SQL, Java, Pandas, NumPy, FastAPI, REST APIs, Docker |
| Machine learning & vision | PyTorch, Scikit-learn, XGBoost, YOLO, OpenCV, SHAP, MLflow |
| Enterprise & tools | Dynamics 365 Business Central (AL), Oracle Fusion AI Agent Studio, Flutter, Git, GitHub, Linux |

## Certifications

| Issuer | Certification |
| :-- | :-- |
| Oracle | Fusion AI Agent Studio Foundations |
| IBM | Machine Learning with Python |
| DeepLearning.AI | Neural Networks and Deep Learning |
| NVIDIA DLI | Applications of AI for Anomaly Detection |

## Activity

<a href="https://github.com/dounia1230?tab=overview">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/github-stats-dark.svg" />
    <img src="./assets/github-stats.svg" width="495" alt="Dounia's GitHub activity: contributions in the last year, stars, public repositories, pull requests and issues. Refreshed daily from GitHub." />
  </picture>
</a>

I live in Casablanca, Morocco, and speak Arabic, French and English.
