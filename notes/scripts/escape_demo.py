"""Week 16: output encoding turns markup into plain text."""
from html import escape

comment = "<script>alert(1)</script>"
print("Unsafe:", f"<p>{comment}</p>")
print("Safe:  ", f"<p>{escape(comment)}</p>")
