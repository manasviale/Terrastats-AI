# API Documentation — TerraStats AI

Base URL (local): `http://127.0.0.1:8000`

---

## 1. `GET /`
- **Purpose**: Basic API liveness check.
- **Parameters**: None.
- **Response (`200 OK`)**:
  ```json
  {
    "message": "Demo Data Integration API is running"
  }
  ```

---

## 2. `GET /dashboard`
- **Purpose**: Serves the main TerraStats AI HTML dashboard (`static/index.html`) with `Cache-Control: no-store, no-cache, must-revalidate`.
- **Parameters**: None.
- **Response (`200 OK`)**: `text/html` (`static/index.html`).
- **Errors**:
  - `404 Not Found`: `"Dashboard UI not found. Create static/index.html first."`

---

## 3. `GET /health`
- **Purpose**: Verifies ClickHouse connectivity by executing `SELECT 1`.
- **Parameters**: None.
- **Response (`200 OK`)**:
  ```json
  {
    "status": "healthy",
    "clickhouse": 1
  }
  ```
- **Errors**:
  - `503 Service Unavailable`: `"Unable to connect to ClickHouse. Check its status and credentials."`

---

## 4. `GET /languages/top`
- **Purpose**: Returns top Indian languages by speaker count (Census 2011, `area_name = 'INDIA'`, `toUInt32(language_code) % 1000 = 0`).
- **Query Parameters**:
  - `limit` (optional `int`, default `10`, valid range `1..50`).
- **Example Request**: `GET /languages/top?limit=5`
- **Example Response (`200 OK`)**:
  ```json
  {
    "area": "India",
    "year": 2011,
    "count": 5,
    "data": [
      { "language": "HINDI", "speakers": 528347193 },
      { "language": "BENGALI", "speakers": 97237669 }
    ]
  }
  ```
- **Errors**:
  - `400 Bad Request`: `"Limit must be between 1 and 50"`
  - `500 Internal Server Error`: `"Unable to retrieve language data"`

---

## 5. `GET /population/top`
- **Purpose**: Returns top sovereign countries by population (World Bank 2025, filtered by `data/country_codes.json`).
- **Query Parameters**:
  - `limit` (optional `int`, default `10`, valid range `1..50`).
- **Example Request**: `GET /population/top?limit=3`
- **Example Response (`200 OK`)**:
  ```json
  {
    "count": 3,
    "data": [
      { "country": "India", "population": 1463865525, "year": 2025 },
      { "country": "China", "population": 1408280000, "year": 2025 }
    ]
  }
  ```
- **Errors**:
  - `400 Bad Request`: `"Limit must be between 1 and 50"`
  - `500 Internal Server Error`: `"Unable to retrieve population data"`

---

## 6. `POST /ask`
- **Purpose**: Processes a natural-language question using Ollama (`llama3.2`), extracts a `QueryIntent`, and executes a parameterized ClickHouse SQL query.
- **Request Body** (`QuestionRequest`):
  ```json
  {
    "question": "Show the top 5 languages by speakers.",
    "language": "en"
  }
  ```
  - `question` (`str`, required): Natural-language query.
  - `language` (`str`, optional, default `"en"`): Active UI language code; used to translate dynamic LLM clarification messages when `!= "en"`.
- **Example Responses (`200 OK`)**:
  - **Language/State Result**:
    ```json
    {
      "question": "What languages are spoken in Maharashtra?",
      "category": "language",
      "area": "MAHARASHTRA",
      "entity": "Maharashtra",
      "year": 2011,
      "count": 10,
      "data": [
        { "language": "MARATHI", "speakers": 77461172 }
      ]
    }
    ```
  - **Population Result**:
    ```json
    {
      "question": "Show the population of India.",
      "category": "population",
      "entity": "India",
      "count": 1,
      "data": [
        { "country": "India", "population": 1463865525, "year": 2025 }
      ]
    }
    ```
  - **Clarification Needed**:
    ```json
    {
      "question": "countries",
      "category": "population",
      "needs_clarification": true,
      "message": "Would you like to see the most populated countries, least populated countries, or the population of a specific country?"
    }
    ```
  - **Unknown Topic**:
    ```json
    {
      "question": "What is the weather in Delhi?",
      "category": "unknown",
      "needs_clarification": false,
      "message": "I can help you explore country populations and Indian language statistics. Try asking about a country, population ranking, Indian language, or state."
    }
    ```
- **Errors**:
  - `400 Bad Request`: `"Please enter a question"` or `"Please request between 1 and 50 results"`
  - `503 Service Unavailable`: `"Unable to contact Ollama. Check that Ollama is running."`
  - `502 Bad Gateway`: `"Ollama returned an invalid interpretation. Please try again."`
  - `500 Internal Server Error`: `"Unable to retrieve data from ClickHouse"`
