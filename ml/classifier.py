import os

class MLFileClassifier:
    def __init__(self):
        # File type categories
        self.file_types = {
            "Images": [".jpg", ".jpeg", ".png", ".gif"],
            "Documents": [".pdf", ".docx", ".txt", ".xlsx"],
            "Videos": [".mp4", ".mkv", ".avi"],
            "Music": [".mp3", ".wav"],
            "Archives": [".zip", ".rar"]
        }

    def classify_file(self, file_name):
        _, ext = os.path.splitext(file_name)
        ext = ext.lower()

        for category, extensions in self.file_types.items():
            if ext in extensions:
                return category

        return "Others"

    def organize_files(self, folder_path):
        for file in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file)

            if os.path.isfile(file_path):
                category = self.classify_file(file)

                category_folder = os.path.join(folder_path, category)
                os.makedirs(category_folder, exist_ok=True)

                new_path = os.path.join(category_folder, file)
                os.rename(file_path, new_path)

        print("Files organized successfully!")