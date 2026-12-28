"""Prompt template manager: named templates with {variables}, stored as JSON."""

import json
import os
import string


class Template:
    def __init__(self, name, body, description=""):
        self.name = name
        self.body = body
        self.description = description

    @property
    def variables(self):
        return sorted({
            field for _lit, field, _spec, _conv
            in string.Formatter().parse(self.body) if field
        })

    def render(self, **values):
        missing = [v for v in self.variables if v not in values]
        if missing:
            raise KeyError("missing variables: %s" % ", ".join(missing))
        return self.body.format(**values)

    def to_dict(self):
        return {"name": self.name, "body": self.body,
                "description": self.description}

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["body"], data.get("description", ""))


class TemplateStore:
    """A tiny JSON-backed collection of templates."""

    def __init__(self, path=None):
        self.path = path
        self._templates = {}
        if path and os.path.exists(path):
            with open(path) as handle:
                for item in json.load(handle):
                    template = Template.from_dict(item)
                    self._templates[template.name] = template

    def add(self, template, overwrite=False):
        if template.name in self._templates and not overwrite:
            raise ValueError("template already exists: %s" % template.name)
        self._templates[template.name] = template
        return template

    def get(self, name):
        if name not in self._templates:
            raise KeyError("no such template: %s" % name)
        return self._templates[name]

    def remove(self, name):
        del self._templates[name]

    def names(self):
        return sorted(self._templates)

    def render(self, name, **values):
        return self.get(name).render(**values)

    def save(self, path=None):
        target = path or self.path
        if not target:
            raise ValueError("no path given for saving templates")
        with open(target, "w") as handle:
            json.dump([t.to_dict() for t in self._templates.values()],
                      handle, indent=2)
        self.path = target
