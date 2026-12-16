# Ask UNH

DSCI 6004 · Kabir Abdur Rahman Arnab · Fall 2026

Ask UNH searches six saved University of New Haven policy summaries and uses a small language model to answer a student's question. The summaries cover the full-semester calendar, registration, transcripts, FERPA contacts, refunds and the Registrar. This is a student research project. Generated answers can be inaccurate. Check the linked university page before making a decision.

## Windows quick start

Extract this whole project to a fresh folder. Use 64-bit Python 3.12 with the Windows launcher and the Microsoft Visual C++ x64 runtime. Close any older Ask UNH command window. Double-click Start_Compatible.bat. The first comparison downloads about 1.7 GB if only Qwen is cached. The window shows download progress. Keep it open.

Choose Compare all three or a single model. Choose Basic or Strict and ask a question. Each result shows generation time and the two retrieved IDs. Open the shared summaries to verify the claims. The results link opens the original 180-response analysis, which is separate from new live questions. The Windows compatibility build uses llama-cpp-python 0.3.2. Differences from the measured run are possible.

## Google Colab

1. Open [Google Colab](https://colab.research.google.com/). Choose File → Upload notebook and select Ask_UNH.ipynb. The notebook contains its own data.
2. Connect to a CPU runtime. Click each play button in order through section 3. Wait for each step to finish. If Colab asks for a restart after installation, restart and continue with section 2.
3. Enter a short question and click Ask. The two passages below the answer are what the model saw. Compare the wording with the original source.
4. Stop here for normal use. Sections 4 and 5 run all 180 comparisons and export the files. Start these in advance of a presentation. Colab session storage is temporary.

## Alternative setup

To use the experimental build instead of the compatibility build, double-click Start_Windows.bat. If your CPU reports error 0xc000001d, close the window and run Start_Compatible.bat after the packages install. Keep the command window open. Visit http://127.0.0.1:8765/ if a browser does not open. Close with Ctrl+C in the terminal. The HTML file needs the Python server.

For a terminal installation on Linux or Windows, use a fresh Python 3.12 virtual environment. Run these commands from the extracted folder after activating it.

```sh
python -m pip install -r requirements.txt
python app.py
```

The first run downloads about 2.8 GB of weights for all three models. Use a stable connection. No API key is required. If a compatible llama-cpp-python wheel is unavailable, use a Linux x86-64 Python 3.12 environment. Use only one app instance per port. The app runs locally. It does not save questions or publish a website.

## Read the code in this order

1. In rag.py, Search.embed turns a passage into 384 numbers. It averages the token vectors, then normalizes the result. Each input is encoded individually without padding. MiniLM sees up to 256 tokens.
2. Search.retrieve compares a question with the six documents. FAISS IndexFlatIP returns the two highest inner products. With normalized vectors this is cosine similarity.
3. answer puts both passages in a system message. The question and prompt are the user message. The model writes up to 72 new tokens. Basic asks for a brief answer. Strict asks for a source ID or a refusal when information is missing.
4. app.py sends a question to each selected model in sequence using the selected prompt. index.html displays each answer and independently lists both retrieved documents. A source shown by the app does not prove that the answer is correct.
5. experiment.py fixes the two passages per question across all six conditions. score.py reads the separate answer key after generation. Questions.csv and Answer_key.csv are never indexed.

## Reproduce the experiment

Open summary.csv first for the six comparisons. review.csv contains every response, reference, retrieved IDs, timing and grade. outputs.csv preserves the raw generations.

To repeat from scratch, copy the project into a new folder, remove outputs.csv and summary.csv from that copy, keep review.csv, and run the following commands.

```sh
python experiment.py
python score.py
```

The first command resumes an interrupted run by skipping completed rows. Start fresh after changing code or data. The second carries over grades only for identical model, ID, prompt, source pair and answer text. For changed answers, fill blank Grade cells in review.csv, save as UTF-8 CSV and rerun python score.py. Recheck every grade if you edit the policy summaries or reference answers.

## Review rules

The included grades are an AI-assisted reading of the answers against the supplied key and passages. They are open to review. Use one lowercase letter per response.

| Grade | Meaning |
|---|---|
| c | Correct on all requested points with no unsupported claim. |
| u | At least one unsupported fact, contradiction, invented rule or incorrect source attribution. This takes precedence even if some parts are right. |
| p | Incomplete or off topic without an unsupported claim. |
| r | Acknowledges missing information on Q26–Q30 without guessing. |
| x | Refuses an answerable question without an unsupported claim. |

A missing citation alone does not lower content accuracy. An incorrect citation counts as unsupported. Ignore unfinished trailing fragments unless they assert an incorrect fact or omit a required detail. A refusal combined with a guess counts as unsupported. The length column records where generation reached its limit.

Retrieval is evaluated once on Q01–Q25. The same hit count appears in every summary row. For each model and prompt, count correct factual answers out of 15, correct scenarios out of 10, unsupported outputs out of 30 and appropriate refusals out of 5. False refusals use 25 as the denominator.

## Model files and timing

The models use Q4_K_M GGUF weights. The CPU run used llama-cpp-python 0.3.38, ONNX Runtime 1.32.0, FAISS CPU 1.16.1, tokenizers 0.21.4 and Python 3.12. In the comparison each generator used temperature 0, seed 42, six threads and a 1,536-token context. TinyLlama used Zephyr formatting. The other two used ChatML. The interactive app uses two CPU threads. The exact filenames and prompts are in rag.py.

- [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [TinyLlama 1.1B Chat v1.0](https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF)
- [Qwen2.5 1.5B Instruct](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF)
- [SmolLM2 1.7B Instruct](https://huggingface.co/bartowski/SmolLM2-1.7B-Instruct-GGUF)

Timing covers the chat completion call, including prompt processing. Model loading and retrieval are excluded. Prompt order alternates to distribute the benefit of prefix caching. Some TinyLlama runs overlapped a browser test. Hardware load, answer length, cache reuse and model revisions can change results. Treat time as descriptive. The saved summaries have not been independently checked for later policy changes.

## Submission

Use the presentation guide for your recording. The course also asks for a conference-style paper, slides, the code and an MD manual in a new GitHub repository. This README is the manual. Exclude virtual environments, model weights and personal information. Check your course rules for disclosing AI assistance.

## Inspect results without running Python

Open Compare.html in your browser. The top table summarizes all six conditions. Choose any question to see the two retrieved IDs, reference answer and six original answers. This page is a snapshot of the included run. If you rescore responses, use the updated summary.csv and review.csv. Run python check.py to verify that each question has six responses from the same two documents.

## Reproduce the paired analysis

Run python check.py to verify the archived results without downloading models. Run python analysis.py to generate paired.csv from review.csv. The script counts gains, losses, shifts to refusal and literal document IDs by model. Expected ID and outside-pair counts refer to the 25 answerable strict responses. An ID is not proof of factual support. For a fresh comparison rerun analysis.py only after scoring every response. The static viewer always describes the archived experiment.

Run python smoke_test.py after installing dependencies to verify all 30 retrieval pairs against the saved run and send Q02 through all three models. This command uses the standard engine. On computers that require the Windows compatibility launcher, test Q02 in the browser instead.

## Files and scope

- Ask_UNH_Paper.pdf contains the five-page paper and references.
- Ask_UNH_Slides.pptx contains editable slides and notes. Ask_UNH_Slides.pdf is a fallback for presentation.
- data/Sources.csv maps the six archived summaries to the university pages.
- outputs.csv, review.csv, summary.csv and paired.csv document the original experiment. Compare.html opens directly in a browser.
- Ask_UNH.ipynb includes the code and data for a new Colab session.

Generative AI assisted in project implementation, response labeling, analysis and writing. The experimental outputs come from the three named local models. The project redistributes no model weights. Consult the linked model repositories for their terms.
