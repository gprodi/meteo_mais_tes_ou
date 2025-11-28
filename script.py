import os

def create_project_structure():
    # Définition de l'arborescence
    # Clé = Nom du dossier ("." pour la racine)
    # Valeur = Liste des fichiers à créer dans ce dossier
    structure = {
        ".": [
            "main.py",
            ".env.example",
            "requirements.txt",
            "README.md",
            "PROMPTS_HISTORY.md"
        ],
        "src": [
            "__init__.py", # Important pour que Python reconnaisse le dossier comme un package
            "config.py",
            "api_client.py",
            "utils.py"
        ],
        "tests": [
            "__init__.py",
            "test_integration.py"
        ]
    }

    print("🚀 Initialisation de l'arborescence du projet...")

    for folder, files in structure.items():
        # 1. Création du dossier (sauf si c'est la racine)
        if folder != ".":
            os.makedirs(folder, exist_ok=True)
            print(f"📁 Dossier créé/vérifié : {folder}/")

        # 2. Création des fichiers vides
        for filename in files:
            # Construction du chemin complet
            file_path = os.path.join(folder, filename) if folder != "." else filename
            
            # Création du fichier vide s'il n'existe pas déjà
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    pass  # Crée un fichier vide
                print(f"    📄 Fichier créé : {file_path}")
            else:
                print(f"    ⚠️  Fichier existant (ignoré) : {file_path}")

    print("\n✅ Structure terminée ! Tu peux maintenant coller le code dans les fichiers.")

if __name__ == "__main__":
    create_project_structure()