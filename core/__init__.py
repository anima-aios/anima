# Copyright 2026 Anima-AIOS Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Memora v4.0 Phase 5 - Core Modules

try:
    from .normalization_engine import NormalizationEngine
except ImportError:
    from normalization_engine import NormalizationEngine
try:
    from .dimension_calculator import DimensionCalculator
except ImportError:
    from dimension_calculator import DimensionCalculator
try:
    from .cognitive_profile import CognitiveProfileGenerator
except ImportError:
    from cognitive_profile import CognitiveProfileGenerator
try:
    from .exp_tracker import EXPTracker
except ImportError:
    from exp_tracker import EXPTracker
try:
    from .team_scanner import TeamScanner
except ImportError:
    from team_scanner import TeamScanner
try:
    from .profile_card import ProfileCardGenerator
except ImportError:
    from profile_card import ProfileCardGenerator

# v6.4.0 new modules
try:
    from .memory_compressor import MemoryCompressor
except ImportError:
    from memory_compressor import MemoryCompressor
try:
    from .cold_start_snapshot import ColdStartSnapshot
except ImportError:
    from cold_start_snapshot import ColdStartSnapshot
try:
    from .pattern_tracker import PatternTracker
except ImportError:
    from pattern_tracker import PatternTracker
try:
    from .promotion_engine import PromotionEngine
except ImportError:
    from promotion_engine import PromotionEngine
try:
    from .daily_quest_generator import DailyQuestGenerator
except ImportError:
    from daily_quest_generator import DailyQuestGenerator
try:
    from .dedupe_engine import DedupeEngine
except ImportError:
    from dedupe_engine import DedupeEngine
try:
    from .temporal_filter import TemporalFilter
except ImportError:
    from temporal_filter import TemporalFilter
try:
    from .llm_queue import LLMQueue
except ImportError:
    from llm_queue import LLMQueue

# v6.5.0 memory engine
try:
    from .memory import AnimaMemoryEngine, AnimaDB, AnimaVectorStore
except ImportError:
    pass

__all__ = [
    'NormalizationEngine',
    'DimensionCalculator',
    'CognitiveProfileGenerator',
    'EXPTracker',
    'TeamScanner',
    'ProfileCardGenerator',
    # v6.4.0
    'MemoryCompressor',
    'ColdStartSnapshot',
    'PatternTracker',
    'PromotionEngine',
    'DailyQuestGenerator',
    'DedupeEngine',
    'TemporalFilter',
    'LLMQueue',
    # v6.5.0
    'AnimaMemoryEngine',
    'AnimaDB',
    'AnimaVectorStore',
]
