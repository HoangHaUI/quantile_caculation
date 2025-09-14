# Percentile

- [Overview](#overview)
- [Installation](#installation)
- [Instruction](#instruction)
- [Testing the API](#testing-the-api)
- [Notes](#notes)
## **Overview**
This is a simple **REST API** built with **FastAPI** for managing numeric pools. It provides two endpoints:

1. **POST /pools/create** - Append values to a pool (or create a new pool if it does not exist).
2. **POST /pools** - Query a specific percentile from an existing pool.

The API is designed to be lightweight, efficient, and easy to use.


## **Installation**

### **1. Clone the Repository**
```sh
git clone <repository-url>
cd percentile
```
### **2. Install and Run application**
#### **Install dependencies and activate env (Ignore if using Docker)**

- **Using UV**

  1. Install [uv](https://docs.astral.sh/uv/#installation)

  2. Sync dependencies
      ```sh
      uv sync --dev
      source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
      ```

- **Using Pyenv/pip**

  1. Install [pyenv](https://github.com/pyenv/pyenv?tab=readme-ov-file#installation)

  2. With pyenv installed, install any python3.10 versions
      ```sh
      pyenv install 3.10
      cd percentile
      pyenv shell 3.10
      python -V
      # 3.10.19
      ```

  3. Create the virtual environment and sync dependencies with pip

      ```sh
      python -m venv .venv
      source .venv/bin/activate
      pip install -r requirements.txt
      ```

#### **Running the application**
1. **Option 1: Run without using Docker**
> [!NOTE]
> Remember to activate your venv you create earlier.
```sh
fastapi dev app/main.py
```

2. **Option 2: Run with Docker ( recommend Docker 23.0.1)**

  - A Dockerfile is also provided, config for production. You can build it with:

    ```
    cd percentile
    sudo docker build -t percentile:latest .
    ```

  - Then start a container:

    ```
    docker run -p 8000:80 percentile:latest
    ```
#### **Access the application**
The application will be available at http://127.0.0.1:8000.

You can view the OpenAPI (Swagger UI) at http://127.0.0.1:8000/docs

## **Instruction**
### **Append Values to a Pool**
**Endpoint:** `POST /pools/create`

#### **Request Example:**
```json
{
  "poolId": 12345,
  "poolValues": [10, 20, 30, 40]
}
```

#### **Response Example:**
```json
{"status": "inserted"}  # If the pool is new
{"status": "appended"}  # If values were added to an existing pool
```

---

### **Query a Pool for a Percentile**
**Endpoint:** `POST /pools`

#### **Request Example:**
```json
{
  "poolId": 12345,
  "percentile": 50
}
```

#### **Response Example:**
```json
{
  "quantile": 25,
  "count": 4
}
```

---

## **Testing the API**

### **Running Unit Tests**
We use **FastAPI's test client** for testing.

Run the tests with:
```sh
pytest
```

### **Using cURL for Manual Testing**
#### **Append Values**
```sh
curl -X 'POST' \
  'http://localhost:8000/pools/create' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{"poolId": 123, "poolValues": [1, 3, 5, 7]}'
```

#### **Query a Pool**
```sh
curl -X 'POST' \
  'http://localhost:8000/pools/' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{"poolId": 123, "percentile": 50}'
```

---

## **Notes**
- The API does **not** use a database (in-memory storage only).
- If a pool contains **less than 100 values**, the percentile is computed manually.
- This project is designed for simplicity and speed.
- Using SortedList for optimizing query performance
- Using lock() function to prevent data-race with pools object
---
