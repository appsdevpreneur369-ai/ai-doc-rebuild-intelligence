class HTMLReconstructor:

    def __init__(self, layout_data):
        self.layout = layout_data

    def generate_html(self):

        left_column = []
        right_column = []

        for page in self.layout:
            page_width = page["width"]

            for block in page["blocks"]:
                for line in block["lines"]:
                    for span in line["spans"]:

                        text = span["text"].strip().replace("\n", "")
                        if not text:
                            continue

                        x0 = span["bbox"][0]

                        if x0 < page_width / 2:
                            left_column.append(text)
                        else:
                            right_column.append(text)

        html = f"""
        <html>
        <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: Arial;
                margin: 40px;
            }}
            .container {{
                display: grid;
                grid-template-columns: 65% 35%;
                gap: 30px;
            }}
            .left {{
                padding-right: 20px;
            }}
            .right {{
                background: #f3f3f3;
                padding: 15px;
            }}
            h1 {{
                text-align: center;
            }}
            ul {{
                padding-left: 20px;
            }}
        </style>
        </head>
        <body>
            <h1>{left_column[0] if left_column else ""}</h1>
            <div class="container">
                <div class="left">
                    {"<br>".join(left_column[1:])}
                </div>
                <div class="right">
                    {"<br>".join(right_column)}
                </div>
            </div>
        </body>
        </html>
        """

        return html