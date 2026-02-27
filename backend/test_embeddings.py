import time
import signal

def handler(signum, frame):
    raise Exception("Timed out!")

# Set the signal handler and a 60-second alarm
# Wait, Windows doesn't support signal.alarm. I'll use a thread or just a simple check.
import threading

def test_embeddings():
    try:
        from sentence_transformers import SentenceTransformer
        print(f"Importing SentenceTransformer successful.")
        model_name = "all-MiniLM-L6-v2"
        print(f"Loading model: {model_name}...")
        start = time.time()
        model = SentenceTransformer(model_name)
        end = time.time()
        print(f"Model loaded in {end - start:.2f} seconds.")
        emb = model.encode("Hello world")
        print(f"Embeddings Success: Vector length {len(emb)}")
    except Exception as e:
        print(f"Embeddings Failure: {e}")

if __name__ == "__main__":
    t = threading.Thread(target=test_embeddings)
    t.start()
    t.join(timeout=30)
    if t.is_alive():
        print("Embeddings test timed out after 30 seconds!")
