import csv
from pathlib import Path

class SimpleIterator:
    """
    итератор по путям к файлам
    """
    def __init__(self, source: Path):
        self.source = source
        self.file_paths: list[Path] = []
        self.counter = 0
        
        self.download_from_csv()


    def download_from_csv(self) -> None:
        """
        читает пути к файлам из csv и сохраняет их в список
        """
        keys = ['absolute_path', 'relative_path', 'filename']

        with self.source.open(mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                for key in keys:
                    if key in row:
                        self.file_paths.append(Path(row[key]))
                        break        


    def __iter__(self) -> "SimpleIterator":
        return self


    def __next__(self) -> Path:
        if self.counter < len(self.file_paths):
            res = self.file_paths[self.counter]
            self.counter += 1
            return res
        else:
            raise StopIteration