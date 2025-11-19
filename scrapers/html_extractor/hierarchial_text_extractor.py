from typing import List
import json
from bs4 import BeautifulSoup, NavigableString, Tag


def get_direct_text(tag: Tag):
    """Return only the text directly under the tag (not from children)."""
    parts = []
    for child in tag.children:
        if isinstance(child, NavigableString):
            parts.append(str(child))
    return "".join(parts).strip()

def build_tree(tag: Tag):
    # Skip non-tags
    text = get_direct_text(tag)
    if not hasattr(tag, "children"):
        return {"text": text, "children": []}

    children_nodes = []

    # Recursively process child tags
    for child in tag.children:
        if child.name:  # is a tag
            subtree = build_tree(child)
            if subtree:
                children_nodes.append(subtree)

    # Skip nodes that have no text and no children
    if not text and not children_nodes:
        return None

    if len(children_nodes) == 1 and text == "":  # All children are nodes without direct text
        return children_nodes[0]
    else:
        return {"text": text, "children": children_nodes}



        
def pretty_to_string(tree: dict, current_depth: int = 0, seperators: List[str] = None, indent: int = 2):
    seperators = seperators if seperators is not None else ["\n\n"]
    result = " " * indent * current_depth + tree["text"] + "\n"
    for subtree in tree["children"]:
        result += pretty_to_string(subtree, current_depth + 1)
        if current_depth <= len(seperators) - 1:
            result += seperators[current_depth]
    return result




# ---- Example usage ----

if __name__ == "__main__":
    html = """
    <div>
        <div class="article">
            <h3>Title1</h3>
            <div class="article-body">
                <div>Content 1</div>
                <div><div>2025-11</div></div>
            </div>
        </div>
        <div class="article">
            <h3>Title2</h3>
            <div class="article-body">
                <div>Content 2</div>
                <div>2025-09</div>
            </div>
        </div>
    </div>
    """

    soup = BeautifulSoup(html, "html.parser")
    tree = build_tree(soup)
    print(json.dumps(tree, indent=2))
    print(pretty_to_string(tree))