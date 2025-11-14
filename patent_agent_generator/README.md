# Patent Agent Generator

An advanced AI-powered system for automated patent application generation with multi-agent collaboration, USPTO compliance checking, and professional formatting.

## Overview

The Patent Agent Generator is a comprehensive tool that transforms invention ideas into professional, USPTO-ready patent applications. It uses multiple specialized AI agents working together to:

1. **Capture and structure** your invention idea
2. **Search for prior art** using semantic and keyword-based methods
3. **Analyze Alice compliance** (35 U.S.C. § 101 patent eligibility)
4. **Generate patent drafts** following USPTO MPEP guidelines
5. **Create professional figures** (block diagrams, flowcharts, etc.)
6. **Review applications** from a USPTO examiner's perspective
7. **Iteratively improve** based on examiner feedback
8. **Export to multiple formats** (Markdown, LaTeX, Word)

## Key Features

### 🤖 Multi-Agent Architecture
- **Idea Capture Agent**: Extracts comprehensive technical details
- **Prior Art Search**: Semantic + keyword search across patent databases
- **Alice Test Analyzer**: Ensures patent eligibility under Alice Corp. v. CLS Bank
- **Patent Writer**: Generates USPTO-compliant patent applications
- **USPTO Examiner Agent**: Reviews from examiner's perspective
- **Filing Agent**: Iteratively improves until examiner approval

### ⚖️ Legal Compliance
- **Alice Corp. v. CLS Bank** compliance checking
- **35 U.S.C. § 101-103, 112** analysis
- USPTO MPEP 2019 Patent Eligibility Guidance (PEG)
- Emphasis on hardware requirements and technical improvements
- Non-abstract invention validation

### 📄 Professional Output
- **Markdown**: GitHub-flavored markdown with embedded figures
- **LaTeX**: Professional typesetting with PDF generation
- **Word**: DOCX format with proper formatting and figures

### 🔍 Advanced Prior Art Search
- Semantic similarity using transformer models
- Google Patents integration
- BigQuery patent database access
- Automatic difference analysis

### 📊 Figure Generation
- Block diagrams
- Flowcharts
- System architectures
- Performance graphs
- USPTO-compliant formatting

## Installation

### Prerequisites
- Python 3.9 or higher
- API keys (see Configuration section)

### Install Dependencies

```bash
cd patent_agent_generator
pip install -r requirements.txt
```

### Optional Dependencies

For LaTeX PDF generation:
```bash
# Ubuntu/Debian
sudo apt-get install texlive-full

# macOS
brew install texlive
```

For Graphviz (flowcharts):
```bash
# Ubuntu/Debian
sudo apt-get install graphviz

# macOS
brew install graphviz
```

## Configuration

### 1. Copy Environment Template
```bash
cp .env.example .env
```

### 2. Add Your API Keys

Edit `.env` and add your API keys:

```bash
# Required
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional but recommended
GOOGLE_CLOUD_PROJECT_ID=your_gcp_project_id
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
GOOGLE_SEARCH_API_KEY=your_google_search_api_key
GOOGLE_SEARCH_ENGINE_ID=your_custom_search_engine_id

# Optional
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Validate Configuration

```bash
python config.py
```

You should see: `✓ Configuration is valid!`

## Usage

### Command Line - Interactive Mode

```bash
python orchestrator.py
```

This will start an interactive session where you can describe your invention.

### Command Line - Direct Input

```bash
python orchestrator.py "Your invention description here..."
```

### Programmatic Usage

```python
import asyncio
from orchestrator import PatentAgentOrchestrator

async def generate_patent():
    invention_idea = """
    A GPU-accelerated neural network training system that dynamically optimizes
    memory allocation across multiple GPUs. The system uses custom CUDA kernels
    and achieves 50x speedup compared to traditional methods...
    """

    orchestrator = PatentAgentOrchestrator(max_iterations=3)
    filing_package = await orchestrator.generate_patent_application(invention_idea)

    print(f"Patent generated: {filing_package.patent_draft.title}")
    print(f"Status: {filing_package.final_status}")
    print(f"Markdown: {filing_package.markdown_path}")
    print(f"Word: {filing_package.word_path}")

    return filing_package

asyncio.run(generate_patent())
```

### Examples

Run the included examples:

```bash
python example.py
```

Choose from:
1. GPU-Accelerated ML Training (comprehensive)
2. Quantum-Resistant Cryptography
3. Simple Video Processing

## What to Include in Your Invention Description

For best results, include:

### ✅ Required Information
- **Technical Problem**: What problem are you solving?
- **Current Limitations**: What's wrong with existing solutions?
- **Your Solution**: How does your invention work?
- **Key Innovations**: What makes it novel?

### 🔧 Hardware Details (Critical for Alice Compliance)
- Specific hardware components (GPU, CPU, FPGA, ASIC)
- Why hardware is **necessary** (not just faster)
- Hardware specifications and capabilities
- What can't be done without specialized hardware

### 📈 Technical Improvements
- Performance gains (with numbers: "50x faster")
- Efficiency improvements ("70% less memory")
- New capabilities ("enables real-time processing")
- Measurable benefits

### 💡 Implementation Details
- Algorithms used
- Software components
- System architecture
- Data flow

### 🧮 Computational Complexity
- Time complexity (Big-O notation)
- Space complexity
- Why "paper and pencil" is infeasible
- Example calculations

## Example Invention Description

```
Title: GPU-Accelerated Neural Network Training with Dynamic Memory Optimization

Problem:
Training large neural networks (100B+ parameters) is impractically slow on CPUs
and faces memory constraints even on GPUs. Current GPU-based training with
static memory allocation achieves only 60% GPU utilization.

Our Solution:
A system that dynamically optimizes GPU memory allocation using real-time
computational graph analysis. The system:
- Predicts memory requirements using lightweight ML
- Allocates memory across multiple GPUs to minimize transfers
- Uses custom CUDA kernels for gradient aggregation

Hardware Requirements:
- Minimum 4x NVIDIA A100/H100 GPUs (40GB+ memory each)
- NVLink interconnect (900 GB/s bandwidth)
- Tensor cores for mixed-precision training

Why Hardware is Necessary:
- Processing 1TB of data = 8 trillion bits (impossible to process manually)
- 100B parameters = 10^15 operations per iteration (1 petaflop/s needed)
- Real-time requirement: 100ms/batch (CPU takes 10+ seconds)
- Requires GPU tensor cores (10x faster than CPU for FP16 math)

Technical Improvements:
- 50x faster than traditional GPU parallelism
- 90% GPU utilization (vs. 60% prior art)
- Enables models 3x larger on same hardware
```

## Output Files

After generation, you'll find:

```
output/
├── figures/
│   ├── fig_1_block_diagram.png
│   ├── fig_2_flowchart.png
│   └── ...
├── drafts/
│   └── [intermediate versions]
└── final/
    ├── Your_Invention_Title_v1.md      # Markdown
    ├── Your_Invention_Title_v1.tex     # LaTeX source
    ├── Your_Invention_Title_v1.pdf     # LaTeX PDF (if available)
    └── Your_Invention_Title_v1.docx    # Word document
```

## Understanding the Output

### Patent Sections

Each generated patent includes:

1. **Title**: Concise, descriptive (50-150 characters)
2. **Abstract**: Summary (≤150 words)
3. **Background**: Technical field and prior art limitations
4. **Summary**: High-level description of invention
5. **Brief Description of Drawings**: Figure descriptions
6. **Detailed Description**: Comprehensive technical details
7. **Claims**: Legal claims (independent and dependent)
8. **Examples**: Working examples with specific parameters

### Claims Structure

- **Independent Claims**: Broad protection (Claims 1, 6, 13)
- **Dependent Claims**: Narrow, specific embodiments
- Proper format: Preamble + Transition + Body
- Alice-compliant language emphasizing hardware

### Alice Compliance

The system ensures:
- ✅ Emphasis on **specific hardware** (not "generic computer")
- ✅ **Technical improvements** with measurable benefits
- ✅ **Inventive concept** beyond abstract idea
- ✅ Justification for why hardware is **necessary**
- ✅ Computational complexity demonstration

## Workflow Details

### Step-by-Step Process

```
1. Idea Capture (1-2 min)
   └─> Structured InventionProfile

2. Prior Art Search (2-5 min)
   └─> 20 relevant patents with similarity scores

3. Alice Analysis (1 min)
   └─> Compliance report with recommendations

4. Patent Drafting (3-5 min)
   └─> Complete patent application (15-20 claims)

5. Figure Generation (1-2 min)
   └─> 4-6 professional diagrams

6. Examiner Review (2 min)
   └─> Detailed examination report with scores

7. Iterative Improvement (2-4 min per iteration)
   └─> Amendments to address objections

8. Export (1 min)
   └─> Markdown, LaTeX, Word formats

Total Time: 15-30 minutes
```

### Iteration Process

The system iterates until:
- Examiner score ≥ 85/100, OR
- Maximum iterations reached (default: 3)

Each iteration:
1. Examiner reviews application
2. Identifies objections (§ 101, 102, 103, 112)
3. Filing agent generates amendments
4. Application is revised
5. Repeat

## Advanced Features

### Custom Configuration

Modify `config.py` or set environment variables:

```bash
# Model selection
DEFAULT_LLM_MODEL=claude-3-5-sonnet-20241022
DEFAULT_TEMPERATURE=0.3

# Output settings
OUTPUT_DIRECTORY=./output
FIGURE_DPI=300
FIGURE_FORMAT=png

# Iteration limits
MAX_ITERATIONS=3
```

### Programmatic Access to Agents

```python
from agents.alice_analyzer import AliceTestAnalyzer
from models import InventionProfile

analyzer = AliceTestAnalyzer()
result = await analyzer.execute(invention_profile)

print(f"Alice Compliant: {result.alice_compliant}")
print(f"Recommendations: {result.recommendations}")
```

### Custom Figure Generation

```python
from utils.figure_generator import FigureGenerator
from models import PatentFigure

generator = FigureGenerator()
figure_spec = PatentFigure(
    figure_number=1,
    figure_type="block_diagram",
    title="System Architecture",
    description="Block diagram showing overall system",
    elements=["GPU", "CPU", "Memory", "Controller"]
)

path = generator.generate_figure(figure_spec, invention_profile)
```

## Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Ensure `.env` file exists in `patent_agent_generator/` directory
- Check that `ANTHROPIC_API_KEY=your_key` is set correctly
- Run `python config.py` to validate

### "Prior art search failed"
- This is optional; the system will continue without prior art
- To enable: Set `GOOGLE_SEARCH_API_KEY` and `GOOGLE_SEARCH_ENGINE_ID`

### "Figure generation failed"
- Check that matplotlib is installed: `pip install matplotlib`
- For flowcharts, install graphviz: `pip install graphviz` and system graphviz

### "LaTeX PDF generation failed"
- Install LaTeX distribution (texlive)
- The .tex file will still be generated
- You can compile manually: `pdflatex your_file.tex`

### Low Alice Compliance Score
- Ensure you specify **specific hardware** (not just "computer")
- Explain **why hardware is necessary** (computational complexity)
- Include **measurable technical improvements**
- Demonstrate **non-abstract** nature (large data volumes, complex calculations)

## Best Practices

### For Strong Patents

1. **Be Specific About Hardware**
   - ❌ "A computer system"
   - ✅ "A system comprising multiple NVIDIA A100 GPUs with NVLink interconnect"

2. **Quantify Improvements**
   - ❌ "Faster processing"
   - ✅ "50x speedup: 100ms vs. 5000ms on CPU"

3. **Justify Hardware Necessity**
   - ❌ "GPU for better performance"
   - ✅ "Requires GPU tensor cores for 10^15 FP16 operations/second; CPU achieves only 10^12 ops/sec"

4. **Show Computational Complexity**
   - ❌ "Lots of calculations"
   - ✅ "O(n³) complexity with n=10^6; total: 10^18 operations; infeasible with paper and pencil"

5. **Emphasize Technical Improvements**
   - ❌ "Better results"
   - ✅ "90% GPU utilization vs. 60% in prior art; enables 3x larger models"

## Citation

If you use this system in your research or patent applications, please cite:

```
Patent Agent Generator
https://github.com/ntuee10/patents-public-data
Multi-Agent System for Automated USPTO Patent Application Generation
```

## License

See LICENSE file for details.

## Contributing

See CONTRIBUTING.md for guidelines.

## Disclaimer

This system generates draft patent applications for review. Always have a qualified patent attorney review your application before filing with the USPTO. This system is not a substitute for professional legal advice.

## Support

For issues, questions, or contributions:
- GitHub Issues: https://github.com/ntuee10/patents-public-data/issues
- Documentation: See ARCHITECTURE.md for system design details

## Changelog

### Version 1.0.0 (2024-11)
- Initial release
- Multi-agent patent generation
- Alice Corp. v. CLS Bank compliance
- Prior art search with semantic similarity
- USPTO examiner review simulation
- Iterative improvement workflow
- Export to Markdown, LaTeX, Word
- Professional figure generation

---

**Built with ❤️ for innovators and patent professionals**
