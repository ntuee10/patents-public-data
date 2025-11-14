# Comprehensive Usage Guide

## Table of Contents
1. [System Overview](#system-overview)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Basic Usage](#basic-usage)
5. [Advanced Usage](#advanced-usage)
6. [Understanding Output](#understanding-output)
7. [Alice Compliance](#alice-compliance)
8. [Best Practices](#best-practices)
9. [Troubleshooting](#troubleshooting)

## System Overview

The Patent Agent Generator is a multi-agent AI system that automates patent application generation with the following workflow:

```
User Idea → Capture → Prior Art Search → Alice Analysis → Drafting →
Figure Generation → Examiner Review → Iterative Improvement → Export
```

## Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/ntuee10/patents-public-data.git
cd patents-public-data/patent_agent_generator
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Optional Dependencies

**For LaTeX PDF Generation:**
```bash
# Ubuntu/Debian
sudo apt-get install texlive-full

# macOS
brew install texlive

# Windows
# Download and install MiKTeX from https://miktex.org/
```

**For Advanced Flowcharts:**
```bash
# Ubuntu/Debian
sudo apt-get install graphviz

# macOS
brew install graphviz

# Windows
# Download from https://graphviz.org/download/
```

## Configuration

### Required: Anthropic API Key

1. **Get API Key**:
   - Visit https://console.anthropic.com/
   - Sign up or log in
   - Go to API Keys section
   - Create a new API key

2. **Configure Environment**:
```bash
cp .env.example .env
nano .env  # or use your preferred editor
```

3. **Add API Key**:
```bash
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Optional: Google Cloud (for Enhanced Prior Art Search)

1. **Set Up Google Cloud Project**:
   - Go to https://console.cloud.google.com/
   - Create a new project
   - Enable Custom Search API
   - Create credentials

2. **Add to .env**:
```bash
GOOGLE_SEARCH_API_KEY=your_google_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id
GOOGLE_CLOUD_PROJECT_ID=your_project_id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

### Validate Configuration

```bash
python config.py
```

Expected output:
```
✓ Configuration is valid!
```

## Basic Usage

### Method 1: Interactive Mode (Recommended for First Time)

```bash
python orchestrator.py
```

The system will prompt you to describe your invention. Include:
- Technical problem
- Your solution
- Hardware requirements
- Computational complexity
- Measurable improvements

**Example Input:**
```
A GPU-accelerated neural network training system for large language models.
The system processes 1TB of training data using multiple NVIDIA A100 GPUs
with custom CUDA kernels. Traditional CPU training takes weeks; our system
completes training in hours. The system dynamically allocates memory across
GPUs based on computational graph analysis, achieving 90% GPU utilization
vs. 60% in prior art. Requires NVLink (900GB/s) for inter-GPU communication.
Mathematical operations: 10^15 floating-point operations per second (1 petaflop),
infeasible on CPU.
```

### Method 2: Command Line

```bash
python orchestrator.py "Your complete invention description here..."
```

### Method 3: Run Examples

```bash
python example.py
```

Choose from pre-built examples:
1. GPU-Accelerated ML Training (comprehensive)
2. Quantum-Resistant Cryptography
3. Simple Video Processing

### Method 4: Programmatic (Python Script)

Create a file `my_patent.py`:

```python
import asyncio
from orchestrator import PatentAgentOrchestrator

async def main():
    invention_idea = """
    [Your detailed invention description here]
    """

    orchestrator = PatentAgentOrchestrator(max_iterations=3)
    filing_package = await orchestrator.generate_patent_application(invention_idea)

    print(f"✓ Patent Generated: {filing_package.patent_draft.title}")
    print(f"  Claims: {len(filing_package.patent_draft.claims)}")
    print(f"  Alice Compliant: {filing_package.patent_draft.alice_test_result.alice_compliant}")
    print(f"  Examiner Score: {filing_package.examination_reports[-1].overall_score:.1f}/100")

    return filing_package

if __name__ == "__main__":
    asyncio.run(main())
```

Run:
```bash
python my_patent.py
```

## Advanced Usage

### Customizing Iteration Limit

```python
# Allow more iterations for complex inventions
orchestrator = PatentAgentOrchestrator(max_iterations=5)
```

### Accessing Individual Agents

```python
from agents.alice_analyzer import AliceTestAnalyzer
from agents.idea_capture_agent import IdeaCaptureAgent
from models import InventionProfile

# Use idea capture separately
idea_agent = IdeaCaptureAgent()
invention_profile = await idea_agent.execute(user_idea)

# Analyze Alice compliance
alice_agent = AliceTestAnalyzer()
alice_result = await alice_agent.execute(invention_profile)

print(f"Alice Compliant: {alice_result.alice_compliant}")
for rec in alice_result.recommendations:
    print(f"  - {rec}")
```

### Custom Prior Art Search

```python
from utils.prior_art_search import PriorArtSearcher

searcher = PriorArtSearcher()
prior_art = await searcher.search(invention_profile, max_results=30)

for art in prior_art[:5]:
    print(f"{art.title}: {art.similarity_score:.2f}")
```

### Custom Figure Generation

```python
from utils.figure_generator import FigureGenerator
from models import PatentFigure

generator = FigureGenerator()

custom_figure = PatentFigure(
    figure_number=1,
    figure_type="block_diagram",
    title="Custom System Architecture",
    description="Detailed block diagram of the invention",
    elements=["Input Module", "GPU Processing", "Output Module"]
)

path = generator.generate_figure(custom_figure, invention_profile)
print(f"Figure saved to: {path}")
```

### Exporting Specific Formats

```python
from utils.exporters import MarkdownExporter, WordExporter, LaTeXExporter

# Export only to Word
word_exporter = WordExporter()
word_path = word_exporter.export(patent_draft)

# Export only to Markdown
md_exporter = MarkdownExporter()
md_path = md_exporter.export(patent_draft)
```

## Understanding Output

### File Structure

```
output/
├── figures/                    # Generated figures
│   ├── fig_1_block_diagram.png
│   ├── fig_2_flowchart.png
│   └── ...
├── drafts/                     # Intermediate drafts
│   └── [saved during generation]
└── final/                      # Final output files
    ├── Your_Patent_Title.md    # Markdown version
    ├── Your_Patent_Title.tex   # LaTeX source
    ├── Your_Patent_Title.pdf   # PDF (if LaTeX installed)
    └── Your_Patent_Title.docx  # Word document
```

### Patent Document Sections

Each generated patent includes:

1. **Title**: Concise, descriptive (USPTO requirement: ≤500 characters)

2. **Abstract**: 150 words max summary

3. **Background**:
   - Field of the Invention
   - Description of Related Art
   - Limitations of prior art

4. **Summary of the Invention**: High-level description

5. **Brief Description of Drawings**: Figure descriptions

6. **Detailed Description**: Comprehensive technical details

7. **Claims**: Legal scope (typically 15-20 claims)
   - Independent claims (broad protection)
   - Dependent claims (specific embodiments)

8. **Examples**: Working examples with specific parameters

### Claims Structure

**Independent Claims** (e.g., Claim 1, 6, 13):
```
1. A system for [invention], comprising:
   - a graphics processing unit (GPU) configured to...
   - a controller configured to...
   - wherein the GPU is necessary because...
```

**Dependent Claims** (e.g., Claims 2-5):
```
2. The system of claim 1, wherein the GPU comprises...
3. The system of claim 1, further comprising...
4. The system of claim 2, wherein...
```

### Examination Report Metrics

**Alice Compliance Score** (0-100):
- 85-100: Strong compliance ✅
- 70-84: Moderate, needs improvement ⚠️
- 0-69: Weak, major revision needed ❌

**Novelty Score** (0-100):
- 80-100: Novel over prior art ✅
- 60-79: Some novelty issues ⚠️
- 0-59: Anticipated by prior art ❌

**Clarity Score** (0-100):
- 85-100: Clear and definite ✅
- 70-84: Minor clarity issues ⚠️
- 0-69: Significant clarity problems ❌

**Overall Score** (0-100):
- ≥85: Recommendation = "allowance" ✅
- 70-84: Recommendation = "objection" ⚠️
- <70: Recommendation = "rejection" ❌

## Alice Compliance

### What is Alice Corp. v. CLS Bank?

Supreme Court decision (2014) establishing test for patent eligibility:

**Step 1**: Is the claim directed to an abstract idea?
- Mathematical concepts
- Mental processes
- Fundamental economic practices

**Step 2**: If yes, does it contain an "inventive concept"?
- Specific hardware requirements (not generic)
- Technical improvements to computer functionality
- More than "apply it on a computer"

### How This System Ensures Compliance

1. **Specific Hardware Emphasis**:
   ```
   ✅ "system comprising NVIDIA A100 GPUs with NVLink"
   ❌ "system comprising a computer"
   ```

2. **Technical Improvements**:
   ```
   ✅ "50x faster training: 1 hour vs. 50 hours on CPU"
   ❌ "provides better performance"
   ```

3. **Computational Necessity**:
   ```
   ✅ "requires 10^15 operations/sec (1 petaflop); CPU achieves only 10^12"
   ❌ "computer processes the algorithm"
   ```

4. **Non-Generic Implementation**:
   ```
   ✅ "custom CUDA kernels utilizing tensor cores"
   ❌ "software running on generic hardware"
   ```

### Improving Low Alice Scores

If Alice score < 85:

1. **Add Specific Hardware**:
   - GPU model and specifications
   - Memory requirements
   - Specialized processors (FPGA, ASIC)

2. **Quantify Requirements**:
   - Operations per second
   - Data volumes
   - Memory bandwidth
   - Processing time

3. **Justify Necessity**:
   - Why CPU can't do it
   - Computational complexity
   - Real-time requirements
   - Hardware-specific features

4. **Show Technical Improvements**:
   - Performance gains (with numbers)
   - Efficiency improvements
   - New capabilities enabled
   - Measurable benefits

## Best Practices

### Writing Invention Descriptions

#### Structure Your Description

```
1. Title (1 line)
   GPU-Accelerated [What] for [Purpose]

2. Problem (1-2 paragraphs)
   - What's the technical problem?
   - Why are current solutions inadequate?
   - Specific limitations with numbers

3. Solution (2-3 paragraphs)
   - How does your invention work?
   - Key technical approach
   - Novel aspects

4. Hardware Requirements (1-2 paragraphs)
   - Specific hardware needed
   - Why it's necessary (not just faster)
   - Computational requirements

5. Technical Improvements (1 paragraph)
   - Measurable benefits
   - Comparison to prior art
   - Performance metrics

6. Implementation Details (1-2 paragraphs)
   - Algorithms used
   - Architecture
   - Key components
```

#### Use Numbers and Specifics

❌ **Vague**: "Much faster processing"
✅ **Specific**: "50x faster: 100ms vs 5000ms on CPU"

❌ **Vague**: "Uses GPU for acceleration"
✅ **Specific**: "Requires NVIDIA A100 GPU with 40GB HBM2 memory for storing 100B parameters"

❌ **Vague**: "Complex calculations"
✅ **Specific**: "10^15 floating-point operations per iteration; O(n³) complexity with n=10^6"

#### Emphasize What Can't Be Done Manually

```
"The system processes 1TB of data (8 trillion bits) through a neural network
with 100 billion parameters, performing 10^18 total operations per training run.
This scale of computation is physically impossible to perform with paper and
pencil, would take a human >1 million years, and requires specialized hardware
capable of 1 petaflop/s processing."
```

### Common Mistakes to Avoid

❌ **Generic Computer Language**:
```
"A computer system that processes data using an algorithm..."
```
**Why bad**: Fails Alice test (generic computer implementation)

✅ **Hardware-Specific Language**:
```
"A multi-GPU system comprising at least four NVIDIA A100 GPUs
interconnected via NVLink, wherein the system utilizes GPU tensor
cores for mixed-precision computation..."
```

❌ **No Quantification**:
```
"The invention is faster and more efficient than prior methods."
```
**Why bad**: Not specific, not measurable

✅ **Quantified Improvements**:
```
"The invention achieves 50x speedup (100ms vs 5000ms), 40% reduction
in memory usage (24GB vs 40GB), and 90% GPU utilization vs 60% in
prior art."
```

❌ **Abstract Ideas**:
```
"A method for optimizing business processes using AI..."
```
**Why bad**: Abstract idea, likely fails Alice test

✅ **Concrete Technical Implementation**:
```
"A GPU-accelerated system for real-time supply chain optimization
using neural networks, comprising specialized hardware for processing
10^12 transactions/second, achieving results impossible with conventional
computing..."
```

## Troubleshooting

### Configuration Issues

**Problem**: "ANTHROPIC_API_KEY not found"

**Solution**:
```bash
# Check if .env exists
ls -la .env

# Should see: .env file

# Check contents
cat .env

# Should contain: ANTHROPIC_API_KEY=sk-ant-...

# If missing, create it
cp .env.example .env
nano .env  # Add your API key
```

**Problem**: "Configuration validation failed"

**Solution**:
```bash
python config.py  # Shows missing keys
```

### Generation Issues

**Problem**: "Prior art search failed"

**Solution**: This is non-critical. The system continues without prior art.
To fix:
```bash
# Add to .env:
GOOGLE_SEARCH_API_KEY=your_key
GOOGLE_SEARCH_ENGINE_ID=your_id
```

**Problem**: "Figure generation failed"

**Solution**: Non-critical, patent still generated.
To fix:
```bash
pip install matplotlib graphviz
```

**Problem**: "LaTeX PDF generation failed"

**Solution**: .tex file is still created. Install LaTeX:
```bash
# Ubuntu/Debian
sudo apt-get install texlive-full

# Or compile manually
pdflatex your_file.tex
```

### Quality Issues

**Problem**: Low Alice Compliance Score (<70)

**Solution**:
1. Add specific hardware requirements
2. Quantify computational needs
3. Justify why hardware is necessary
4. Include measurable improvements

**Problem**: Low Novelty Score (<60)

**Solution**:
1. Emphasize differences from prior art
2. Highlight unexpected results
3. Describe novel combinations
4. Add unique technical details

**Problem**: Examiner recommends "rejection"

**Solution**:
1. Review objections in examination report
2. The Filing Agent will automatically address issues
3. System iterates up to max_iterations (default: 3)
4. If still rejected, manually review and add more details

### Performance Issues

**Problem**: "Generation taking too long (>30 minutes)"

**Solution**:
```python
# Reduce iterations
orchestrator = PatentAgentOrchestrator(max_iterations=2)

# Or use faster model in config.py
DEFAULT_LLM_MODEL = "claude-3-haiku"  # Faster, less expensive
```

**Problem**: "API rate limit exceeded"

**Solution**:
```python
# Add delays between calls (modify base_agent.py)
import time
time.sleep(1)  # Add before API calls

# Or reduce iterations
max_iterations=1
```

## Getting Help

### Documentation

- **Quick Start**: See `QUICKSTART.md`
- **Full Documentation**: See `README.md`
- **Architecture**: See `ARCHITECTURE.md`

### Support

- **Issues**: https://github.com/ntuee10/patents-public-data/issues
- **Examples**: Run `python example.py`
- **Validation**: Run `python config.py`

### Before Filing

⚠️ **Important**: This system generates DRAFT patent applications.

**Always have a qualified patent attorney review your application before filing with USPTO.**

This system is a tool to assist in drafting, not a replacement for professional legal advice.

---

**Ready to start? See QUICKSTART.md for a 5-minute tutorial!**
