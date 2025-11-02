"""Test MONAI imports"""
import sys
sys.path.insert(0, '.')

print("Testing MONAI imports...")
print("=" * 50)

# Test configs
try:
    from configs.main_config import get_complete_config
    from configs.class_mapping import CELL_TYPES
    print("✅ Config imports OK")
except Exception as e:
    print(f"❌ Config import error: {e}")
    sys.exit(1)

# Test model architectures
try:
    from src.models.model_architectures import create_model, HematologyDenseNet
    print("✅ Model architecture imports OK")
except Exception as e:
    print(f"❌ Model architecture import error: {e}")
    sys.exit(1)

# Test pipeline
try:
    from src.data.pipeline import FiveStepPipeline
    print("✅ Pipeline import OK")
except Exception as e:
    print(f"❌ Pipeline import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test evaluator
try:
    from src.visualization.evaluation import ModelEvaluator
    print("✅ Evaluator import OK")
except Exception as e:
    print(f"⚠️ Evaluator import warning: {e}")
    print("   (This is optional, can continue without it)")

print("=" * 50)
print("✅ All critical imports successful!")
print(f"📊 Cell types available: {len(CELL_TYPES)}")

