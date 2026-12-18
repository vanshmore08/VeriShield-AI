import os
import pymupdf


OUTPUT_PATH = (
    r"C:\Users\Vansh\Desktop\VeriShield AI"
    r"\sample_documents\demo_tests\06_two_page_test.pdf"
)


def create_page(
    pdf,
    page_number,
    name,
    dob,
    gender,
    id_number,
    address,
    issue_date,
):
    page = pdf.new_page(
        width=595,
        height=842,
    )

    page.insert_text(
        (50, 60),
        "IDENTITY DOCUMENT",
        fontsize=20,
    )

    y = 120

    fields = [
        f"Name : {name}",
        f"Date of Birth: {dob}",
        f"Gender : {gender}",
        f"ID Number : {id_number}",
        f"Address : {address}",
        f"Issue Date : {issue_date}",
    ]

    for field in fields:
        page.insert_text(
            (50, y),
            field,
            fontsize=14,
        )
        y += 45

    page.insert_text(
        (50, 820),
        f"Page {page_number}",
        fontsize=10,
    )


def main():
    os.makedirs(
        os.path.dirname(OUTPUT_PATH),
        exist_ok=True,
    )

    pdf = pymupdf.open()

    create_page(
        pdf,
        1,
        "RAHUL SHARMA",
        "15/04/2002",
        "MALE",
        "XXXX XXXX 1234",
        "123 Sample Road, Pune, Maharashtra",
        "10/01/2025",
    )

    create_page(
        pdf,
        2,
        "PRIYA PATIL",
        "21/08/2001",
        "FEMALE",
        "XXXX XXXX 5678",
        "456 Demo Road, Pune, Maharashtra",
        "15/02/2025",
    )

    pdf.save(
        OUTPUT_PATH
    )

    pdf.close()

    print(
        "Created:",
        OUTPUT_PATH,
    )


if __name__ == "__main__":
    main()