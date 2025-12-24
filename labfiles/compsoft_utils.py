import hashlib
import pickle
import os
import matplotlib.pyplot as plt
from typing import List, Union, Any
from textwrap import fill
import pandas as pd
from pandas import set_option
from IPython.display import clear_output, display, Markdown
from langchain_core.tools import BaseTool

CACHE_DIR = ".cache"
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

set_option('display.width', None)
set_option('display.max_colwidth', None)

def cached(permanent: Union[bool, callable] = True, pred: callable = None):
    def cache(__func, __pred, *args, **kwargs):
        SEP = "$|$"
        cache_token = (
            f"{__func.__name__}{SEP}"
            f"{SEP.join(str(arg) for arg in args)}{SEP}"
            f"{SEP.join( str(key) + SEP * 2 + str(val) for key, val in kwargs.items())}"
        )

        hex_hash = hashlib.sha256(cache_token.encode()).hexdigest()
        cache_filename: str = os.path.join(CACHE_DIR, f"{__func.__name__}-{hex_hash}")

        if os.path.exists(cache_filename):
            with open(cache_filename, "rb") as cache_file:
                return pickle.load(cache_file)

        result = __func(*args, **kwargs)
        if __pred(result):
            with open(cache_filename, "wb") as cache_file:
                pickle.dump(result, cache_file)

        return result

    if callable(permanent):
        def wrapper(*args, **kwargs):
            return cache(permanent, lambda _: True, *args, **kwargs)
        return wrapper
    elif isinstance(permanent, bool) and callable(pred):
        def outer(func):
            if not permanent:
                for file in os.listdir(CACHE_DIR):
                    if file.startswith(f"{func.__name__}-"):
                        os.remove(os.path.join(CACHE_DIR, file))
            def wrapper(*args, **kwargs):
                return cache(func, pred, *args, **kwargs)
            return wrapper
        return outer
    elif isinstance(permanent, bool) and pred is None:
        def wrapper(func):
            if not permanent:
                for file in os.listdir(CACHE_DIR):
                    if file.startswith(f"{func.__name__}-"):
                        os.remove(os.path.join(CACHE_DIR, file))
            def inner(*args, **kwargs):
                return cache(func, lambda _: True, *args, **kwargs)
            return inner
        return wrapper
    else:
        raise ValueError("Invalid predicate")


def plot_embeddings(projected_dataset_embeddings, title = 'Projected Embeddings'):
    plt.figure(figsize=(8, 6))
    plt.scatter(projected_dataset_embeddings[:, 0], projected_dataset_embeddings[:, 1], s=15)
    plt.gca().set_aspect('equal', 'datalim')
    plt.title(title)
    plt.axis('off')

def print_result(output: List[str], wrap_width: int=100):
    # Split the output text into paragraphs
    paragraphs = output.split('\n\n')

    # Wrap each paragraph to a specific width
    wrapped_paragraphs = [fill(paragraph, wrap_width) for paragraph in paragraphs]

    # Join the wrapped paragraphs with newlines
    wrapped_output = '\n\n'.join(wrapped_paragraphs)

    print(wrapped_output)

from IPython.display import HTML, display
import pandas as pd

# Utility function
def show(data: dict | list[dict], row_names: list[str] | None = None):
    if not data:
        print("empty input")
        return
    
    if isinstance(data, list):
        values = data
        columns = data[0].keys()
    elif isinstance(next(iter(data.values())), list):
        values = list(zip(*[v for v in data.values()]))
        columns = data.keys()
    else:
        values = [data.values()]
        columns = data.keys()

    df = pd.DataFrame(values, columns=columns, index=row_names)
    styled_object = (
        df.style
        .set_properties(**{'text-align': 'left'})
        .set_table_styles([dict(selector='th', props=[('text-align', 'left')])])
    )
    
    display(HTML(styled_object.to_html(escape=False)))

def rerender_in_markdown(markdown_content: str) -> None:
    clear_output(wait=True)
    display(Markdown(markdown_content))


def display_table(data: list[list[Any]], headers: list[Any] = None, row_headers: list[Any] = None, corner_header: Any = None, render: bool = True) -> Markdown | None:
    """Renders a Markdown table from a list of lists."""
    # Check dependencies
    if corner_header is not None and (headers is None or row_headers is None):
        raise ValueError("corner_header requires headers and row_headers to be set")
    
    # Check lengths
    if row_headers is not None and len(data) != len(row_headers):
        raise ValueError("data and row_headers must be of equal length")
    if headers is not None and all(len(row) != len(headers) for row in data):
        raise ValueError("data and headers must be of equal length")
    
    # Add corner header
    if corner_header is not None:
        headers.insert(0, corner_header)

    # Add row headers
    if row_headers is not None:
        for i, row in enumerate(data):
            row.insert(0, row_headers[i]) 

    def markdown_table_escape(text: Any) -> Any:
        if not isinstance(text, str):
            return text

        # TODO make this work with codeblocks 
        # We must handle the ` and ```makdown style codes, in their, we must not escape characters
        code_blocks_chunks = text.split("```")
        # Make sure there is at least 2 new lines before and after each code block
        escaped_chunks = [outside_chunk.rstrip("\n") + "\n\n```" + inside_chunk.rstrip("\n") + "\n```\n\n" for outside_chunk, inside_chunk in zip(code_blocks_chunks[::2], code_blocks_chunks[1::2])]

        if len(code_blocks_chunks) % 2 != 0:
            escaped_chunks.append(code_blocks_chunks[-1])

        text = "".join(escaped_chunks)
        return text
    
    # Construct a html based table
    table = "<table>\n"
    if headers is not None:
        table += "<tr>\n" + " ".join(f"<th>\n\n{markdown_table_escape(header)}\n\n</th>" for header in headers) + "</tr>\n"
    for row in data:
        table += "<tr>\n" + " ".join(f"<td>\n\n{markdown_table_escape(item)}\n\n</td>" for item in row) + "</tr>\n"

    if render:
        display(Markdown(table))
    else:
        return Markdown(table)
    

def display_tool(tool: BaseTool):
    tool_str = f"**Name:** {tool.name}  \n"
    tool_str += f"**Description:** {tool.description}  \n"

    args = tool.args

    if args:
        tool_str += display_table(
            data=[[field_name, field.get("type", 'unknown'), field.get("description", ''), field.get("default", '')] for field_name, field in args.items()],
            headers=["Argument", "Type", "Description", "Default Value"],
            render=False,
        ).data

        tool_str += "\n"

        
    display(Markdown(tool_str))