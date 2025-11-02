from __future__ import annotations
import os
from functools import lru_cache
from jinja2 import Environment, FileSystemLoader, select_autoescape, TemplateNotFound

# We assume this file is under src/common/prompts.py
# so project root = two levels up
_DEFAULT_PROMPTS_DIR = os.path.abspath(
    os.path.join( "prompts")
)
print(_DEFAULT_PROMPTS_DIR)
@lru_cache(maxsize=1)
def _get_env(prompts_dir: str = _DEFAULT_PROMPTS_DIR) -> Environment:
    """
    Create and cache a Jinja2 environment pointing to the prompts dir.
    """

    if not os.path.isdir(prompts_dir):
        raise FileNotFoundError(f"Prompts directory not found: {prompts_dir}")

    env = Environment(
        loader=FileSystemLoader(prompts_dir),
        autoescape=select_autoescape(enabled_extensions=(".j2", ".html")),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    return env

def render_template(prompts_dir: str, template_name: str, **kwargs) -> str:
    """
    Render a template from the given directory.
    Usage:
        prompt = render_template(PROMPTS_DIR, "tool_router.j2", user_text="hi")
    """
    env = _get_env(prompts_dir)
    try:
        template = env.get_template(template_name)
    except TemplateNotFound as e:
        raise FileNotFoundError(
            f"Template {template_name!r} not found in {prompts_dir!r}"
        ) from e
    return template.render(**kwargs)

def render_default(template_name: str, **kwargs) -> str:
    """
    Convenience helper when you always use the default prompts dir.
    Usage:
        prompt = render_default("tool_router.j2", user_text="hi")
    """
    return render_template(_DEFAULT_PROMPTS_DIR, template_name, **kwargs)
