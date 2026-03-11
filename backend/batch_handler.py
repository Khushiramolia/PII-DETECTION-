from file_processor import FileProcessor


def process_batch(file_list):
    """
    Process multiple files sequentially.

    Args:
        file_list (list): List of file paths.

    Returns:
        list: Results for all files.
    """

    processor = FileProcessor()

    results = []

    for file in file_list:
        result = processor.process_file(file)
        results.append(result)

    return results


if __name__ == "__main__":

    files = [
        "test_files/sample.pdf",
        "test_files/sample.docx",
        "test_files/sample.csv",
        "test_files/sample.json",
        "test_files/sample.sql",
        "test_files/sample.png"
    ]

    output = process_batch(files)

    for item in output:
        print(item["metadata"]["filename"])
        print(item["text"][:200])
        print("----")