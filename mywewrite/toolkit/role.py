"""
Role management for MyWeWrite.

Handles loading writing styles and reference articles from role directories.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List


@dataclass
class Role:
    """A writing role with style guide and references."""
    name: str
    style: str  # content of style.md
    references: List[str]  # list of reference article contents


def get_roles_dir(skill_dir: Optional[Path] = None) -> Path:
    """Get the roles directory path."""
    if skill_dir is None:
        # Default: assume we're in toolkit/ directory
        skill_dir = Path(__file__).parent.parent
    return skill_dir / "roles"


def list_roles(skill_dir: Optional[Path] = None) -> List[str]:
    """List all available role names."""
    roles_dir = get_roles_dir(skill_dir)
    if not roles_dir.exists():
        return []

    roles = []
    for item in roles_dir.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            # Check if it has at least a style.md
            if (item / "style.md").exists():
                roles.append(item.name)
    return sorted(roles)


def get_role_path(role_name: str, skill_dir: Optional[Path] = None) -> Optional[Path]:
    """Get the directory path for a specific role."""
    roles_dir = get_roles_dir(skill_dir)
    role_dir = roles_dir / role_name
    if role_dir.exists() and role_dir.is_dir():
        return role_dir
    return None


def load_role(role_name: str, skill_dir: Optional[Path] = None) -> Optional[Role]:
    """
    Load a role by name.

    Returns:
        Role object with style and references, or None if role not found.
    """
    role_dir = get_role_path(role_name, skill_dir)
    if role_dir is None:
        return None

    # Load style.md
    style_file = role_dir / "style.md"
    style = ""
    if style_file.exists():
        style = style_file.read_text(encoding="utf-8")

    # Load all reference_*.md files
    references = []
    for ref_file in sorted(role_dir.glob("reference*.md")):
        if ref_file.is_file():
            references.append(ref_file.read_text(encoding="utf-8"))

    return Role(name=role_name, style=style, references=references)


def load_role_or_default(role_name: Optional[str] = None, skill_dir: Optional[Path] = None) -> Role:
    """
    Load a role, or fall back to "default" role.

    If role_name is None or not found, tries to load "default".
    If "default" also doesn't exist, returns an empty Role.
    """
    if role_name:
        role = load_role(role_name, skill_dir)
        if role is not None:
            return role

    # Try default role
    default_role = load_role("default", skill_dir)
    if default_role is not None:
        return default_role

    # Return empty role as last resort
    return Role(name="default", style="", references=[])
