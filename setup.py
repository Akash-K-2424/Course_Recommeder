#!/usr/bin/env python3
"""
Setup script for AI-Powered Personalized Learning Path Recommender
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_requirements():
    """Install required packages"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False
    
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("✅ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def verify_data_files():
    """Verify that data files exist"""
    data_dir = Path(__file__).parent / "data" / "raw"
    csv_file = data_dir / "sample_courses.csv"
    
    if not csv_file.exists():
        print("❌ Sample data file not found")
        print(f"   Expected: {csv_file}")
        return False
    
    print("✅ Sample data file found")
    return True

def run_tests():
    """Run basic tests to verify installation"""
    print("🧪 Running basic tests...")
    
    try:
        # Test core functionality
        result = subprocess.run([
            sys.executable, "test_core.py"
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        if result.returncode == 0:
            print("✅ Core functionality tests passed")
        else:
            print("❌ Core functionality tests failed")
            print(result.stdout)
            print(result.stderr)
            return False
        
        # Test end-to-end functionality
        result = subprocess.run([
            sys.executable, "test_end_to_end.py"
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        if result.returncode == 0:
            print("✅ End-to-end tests passed")
        else:
            print("❌ End-to-end tests failed")
            print(result.stdout)
            print(result.stderr)
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def create_sample_env():
    """Create sample .env file if it doesn't exist"""
    env_file = Path(__file__).parent / ".env"
    
    if not env_file.exists():
        print("📝 Creating sample .env file...")
        env_content = """# Environment variables for Learning Path Recommender
# MongoDB configuration (optional)
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=recommender

# Authentication (optional)
AUTH_JWT_SECRET=your-secret-key-here

# Kaggle API (optional - for Kaggle dataset loading)
# KAGGLE_USERNAME=your-kaggle-username
# KAGGLE_KEY=your-kaggle-key
"""
        env_file.write_text(env_content)
        print("✅ Sample .env file created")
    else:
        print("✅ .env file already exists")

def main():
    """Main setup function"""
    print("🚀 Setting up AI-Powered Personalized Learning Path Recommender")
    print("=" * 70)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Verify data files
    if not verify_data_files():
        sys.exit(1)
    
    # Create sample environment file
    create_sample_env()
    
    # Run tests
    if not run_tests():
        print("\n⚠️  Some tests failed, but the basic setup is complete")
        print("   You can still try running the application")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the demo: python main.py --mode demo")
    print("2. Run interactive mode: python main.py --mode interactive")
    print("3. Run Streamlit app: streamlit run frontend/simple_app.py")
    print("4. Run full app with auth: streamlit run frontend/app.py")
    
    print("\n📚 Available commands:")
    print("  python main.py --help                    # Show help")
    print("  python main.py --mode demo              # Run demo")
    print("  python main.py --mode interactive       # Interactive mode")
    print("  streamlit run frontend/simple_app.py    # Simple Streamlit app")
    print("  streamlit run frontend/app.py           # Full Streamlit app")

if __name__ == "__main__":
    main()
