from app.services.embedding import generate_embedding

vector = generate_embedding("What is Python?")

print("Vector dimensions:", len(vector))
print("First five values:", vector[:5])