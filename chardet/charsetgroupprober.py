######################## BEGIN LICENSE BLOCK ########################
# The Original Code is Mozilla Communicator client code.
#
# The Initial Developer of the Original Code is
# Netscape Communications Corporation.
# Portions created by the Initial Developer are Copyright (C) 1998
# the Initial Developer. All Rights Reserved.
#
# Contributor(s):
#   Mark Pilgrim - port to Python
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA
# 02110-1301  USA
######################### END LICENSE BLOCK #########################

from typing import List, Optional, Union

from .charsetprober import CharSetProber
from .enums import LanguageFilter, ProbingState


class CharSetGroupProber(CharSetProber):

    def __init__(self, lang_filter: LanguageFilter=LanguageFilter.NONE) ->None:
        """Initialize the group prober with an optional language filter."""
        super(CharSetGroupProber, self).__init__()
        self._lang_filter = lang_filter
        self._probers: List[CharSetProber] = []
        self._best_prober: Optional[CharSetProber] = None
        self.reset()

    def reset(self) ->None:
        """Reset all contained probers and internal best prober reference."""
        for p in self._probers:
            p.reset()
        self._best_prober = None

    @property
    def charset_name(self) ->Optional[str]:
        """Return the charset name of the best prober, if any."""
        if self._best_prober is not None:
            return self._best_prober.charset_name
        return None

    @property
    def language(self) ->Optional[str]:
        """Return the language of the best prober, if any."""
        if self._best_prober is not None:
            return self._best_prober.language
        return None

    def feed(self, byte_str: Union[bytes, bytearray]) ->ProbingState:
        """Feed data to all sub-probers and pick the best by confidence."""
        # Feed all sub-probers
        for p in self._probers:
            p.feed(byte_str)

        # Pick the best prober by confidence
        best = None
        best_conf = 0.0
        for p in self._probers:
            try:
                conf = p.get_confidence()
            except Exception:
                conf = 0.0
            if conf > best_conf:
                best_conf = conf
                best = p

        self._best_prober = best

        # Propagate FOUND_IT state if the best prober indicates it
        if best is not None:
            st = getattr(best, "state", None)
            if st == ProbingState.FOUND_IT:
                return ProbingState.FOUND_IT

        # Default to DETECTING
        return ProbingState.DETECTING

    def get_confidence(self) ->float:
        """Return the confidence of the best sub-prober, or 0.0 if none."""
        if self._best_prober is not None:
            try:
                return self._best_prober.get_confidence()
            except Exception:
                return 0.0
        return 0.0
