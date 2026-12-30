import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image, UnidentifiedImageError

import channeltinker
from channeltinkerpil.findbyappearance import populateVisuallySimilar


@patch.object(channeltinker, 'verbosity', 1)
class TestFindByAppearance(unittest.TestCase):
    def test_bad_candidate_reports_its_own_path(self):
        with TemporaryDirectory() as directory:
            candidate = Path(directory) / 'broken.png'
            candidate.write_bytes(b'not an image')
            with redirect_stderr(io.StringIO()) as errors:
                populateVisuallySimilar('reference.png', directory,
                                        image=Image.new('RGB', (1, 1)))
            self.assertIn('* Error opening {}: '.format(candidate),
                          errors.getvalue())

    def test_bad_reference_reports_its_path_and_raises(self):
        with TemporaryDirectory() as directory:
            reference = Path(directory) / 'reference.png'
            reference.write_bytes(b'not an image')
            with redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(UnidentifiedImageError):
                    populateVisuallySimilar(str(reference), directory)
            self.assertIn('* Error opening {}: '.format(reference),
                          errors.getvalue())
