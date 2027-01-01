import fitz


def load_pdf(file_path):

    try:

        document = fitz.open(
            file_path
        )

    except Exception as error:

        raise RuntimeError(
            f"Could not open PDF: {error}"
        )

    pages = []

    try:

        for page_number, page in enumerate(
            document
        ):

            text = page.get_text()

            if text.strip():

                pages.append({

                    "text":
                        text,

                    "page":
                        page_number + 1

                })

    finally:

        document.close()

    return pages