"""Package the built PDF, electronic Tables S16-S24 and their data dictionary.

No scientific computation. Existing output ZIPs are never overwritten.
"""
import argparse
import re
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build_pdf import (ELECTRONIC_TABLES, LOCAL_PUBLICATION_FILES, OUTPUT_PDF,
                       PUBLIC_REPOSITORY, REFERENCE_COMMIT, public_url)


def dictionary_for_package(root):
    source = root / 'data/README.md'
    text = source.read_text(encoding='utf-8')

    def link(match):
        label, destination = match.groups()
        url = urlsplit(destination)
        if url.scheme or destination.startswith('#'):
            return match.group(0)
        target = (source.parent / unquote(url.path)).resolve()
        relative = target.relative_to(root).as_posix()
        if relative in LOCAL_PUBLICATION_FILES:
            destination = target.relative_to(source.parent).as_posix()
        else:
            destination = public_url(root, target)
        if url.fragment:
            destination += '#' + url.fragment
        return f'[{label}]({destination})'

    text = re.sub(r'\[([^\]]*)\]\(([^)]+)\)', link, text)
    return ('> This MDPI package contains the supplementary PDF and electronic '
            'Tables S16-S24. Definitions for other repository files are retained '
            'for context; those files are not included. External links refer to '
            f'the immutable repository revision {REFERENCE_COMMIT}. '
            f'Canonical repository: {PUBLIC_REPOSITORY}.\n\n' + text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f'Refusing to overwrite {output}')
    files = [OUTPUT_PDF, *ELECTRONIC_TABLES]
    for name in files:
        if not (root/name).is_file():
            raise FileNotFoundError(root/name)
    dictionary = dictionary_for_package(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(root/name, name)
        archive.writestr('data/README.md', dictionary.encode('utf-8'))
    print(output)


if __name__ == '__main__':
    main()
