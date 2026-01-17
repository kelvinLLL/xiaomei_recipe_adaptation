# XiaoMei Recipe Studio (Thermomix Adapter)

A smart workbench that converts raw text recipes into structured Thermomix instructions (Time, Temp, Speed) using AI + Physics Rules.

## 🚀 How to Run

1.  **Navigate to the backend directory**:
    ```bash
    cd backend
    ```

2.  **Start the Server**:
    ```bash
    uvicorn main:app --reload
    ```

3.  **Open the App**:
    Open your browser to [http://localhost:8000](http://localhost:8000).

---

## 🛠 Features

*   **Smart Adaptation**: Converts "Saute" → "120°C, Speed Spoon, Reverse".
*   **Memory (RAG)**: Remembers your past edits for similar recipes.
*   **Dietary Substitutions**: "No Pork" -> Swaps to Chicken & adjusts cooking time.
*   **Safety Checks**: Alerts you if you try to boil milk at high speed (Scorch/Splatter risk).
*   **Export**: Save your recipe as a beautiful image card.
