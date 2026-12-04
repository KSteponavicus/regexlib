from hypothesis import strategies as st

from regexlib.ast import Alt, AnyChar, Char, Concat, Epsilon, Regex, Star

# A small alphabet, with special characters, so that random words match
chars = st.sampled_from("ab|*.")

# The trees without subtrees
leaves: st.SearchStrategy[Regex] = (
    st.just(Epsilon()) | st.just(AnyChar()) | st.builds(Char, chars)
)

regexes: st.SearchStrategy[Regex] = st.recursive(
    leaves,
    lambda sub: (
        st.builds(Concat, sub, sub) | st.builds(Alt, sub, sub) | st.builds(Star, sub)
    ),
    max_leaves=8,
)

words = st.text(alphabet="ab|*.", max_size=6)
