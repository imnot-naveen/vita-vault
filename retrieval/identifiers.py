"""Recognize identifiers in query text and source passages."""

import re


ERROR_CODE = re.compile(r'\b(?:0x[0-9a-f]{8}|[a-z]\d-\d{4,5}-\d)\b', re.IGNORECASE)
VITA_FILE_PATH = re.compile(
    r'(?<![\w/])(?:ux0|ur0|uma0|imc0|xmc0|vs0|os0|pd0|sa0|tm0):/?'
    r'(?:[\w.-]+/)*[\w-][\w.-]*\.[a-z0-9]+(?![\w/-]|\.[\w.-])',
    re.IGNORECASE,
)
RELEASE_VERSION = re.compile(
    r'\b(?:v?\d+(?:\.\d+)+|[vr]\d+)(?:[-+][a-z0-9]+(?:[.-][a-z0-9]+)*)?(?!\w|[.+-]\w)',
    re.IGNORECASE,
)


def error_codes(text):
    return set(ERROR_CODE.findall(text.casefold()))


def vita_file_paths(text):
    return {path.replace(':/', ':', 1) for path in VITA_FILE_PATH.findall(text.casefold())}


def release_versions(text):
    return {version.removeprefix('v') for version in RELEASE_VERSION.findall(text.casefold())}
