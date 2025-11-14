# Quick Start Guide

Get your first patent application generated in 5 minutes!

## 1. Install Dependencies (1 minute)

```bash
cd patent_agent_generator
pip install -r requirements.txt
```

## 2. Configure API Keys (2 minutes)

### Get Anthropic API Key
1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create a new key

### Set Up Configuration
```bash
# Copy the example configuration
cp .env.example .env

# Edit .env and add your Anthropic API key
nano .env  # or use any text editor
```

Add this line to `.env`:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Save and exit.

### Validate Configuration
```bash
python config.py
```

You should see: `✓ Configuration is valid!`

## 3. Run Your First Patent Generation (2 minutes)

### Option A: Use Example

```bash
python example.py
```

Choose option 3 for a quick example.

### Option B: Interactive Mode

```bash
python orchestrator.py
```

Describe your invention when prompted. For example:

```
A GPU-accelerated system for real-time image processing using deep learning.
The system processes 4K video at 60fps using NVIDIA tensor cores and custom
CUDA kernels. Traditional CPU processing achieves only 10fps at 1080p,
making GPU acceleration essential. Our system uses a novel prediction
algorithm that reduces computation by 40%.
```

Press Enter twice to submit.

### Option C: Command Line

```bash
python orchestrator.py "Your invention description here..."
```

## 4. Review Output

The system will:
1. ✅ Capture and structure your idea (30 seconds)
2. ✅ Search for prior art (1 minute)
3. ✅ Analyze Alice compliance (30 seconds)
4. ✅ Generate patent draft (2 minutes)
5. ✅ Create figures (30 seconds)
6. ✅ Review with examiner (1 minute)
7. ✅ Export to all formats (30 seconds)

**Total time: ~5-10 minutes**

## 5. Find Your Files

```bash
ls output/final/
```

You'll see:
- `Your_Invention_Title_v1.md` - Markdown version
- `Your_Invention_Title_v1.tex` - LaTeX source
- `Your_Invention_Title_v1.docx` - Word document

## Tips for Better Results

### ✅ DO Include:
- Specific hardware (GPU model, specifications)
- Why hardware is necessary (not just faster)
- Computational complexity (Big-O notation)
- Measurable improvements ("50x faster")
- Technical details (algorithms, architecture)

### ❌ DON'T Include:
- Vague descriptions ("uses AI")
- Generic statements ("runs on a computer")
- No hardware specifics
- No quantified benefits

## Example: Good vs. Bad Description

### ❌ Bad Example:
```
A system that uses AI to process images faster.
It runs on a computer and is better than existing methods.
```

**Why bad?**
- No specific hardware
- No technical details
- No measurable improvements
- Will fail Alice compliance

### ✅ Good Example:
```
A GPU-accelerated image processing system using NVIDIA A100 GPUs with:
- Custom CUDA kernels for convolution (50x faster than CPU: 10ms vs 500ms)
- Tensor core utilization for FP16 operations (10^15 ops/sec required)
- Real-time 4K@60fps processing (impossible on CPU: achieves only 1080p@10fps)
- Novel sparse convolution algorithm reducing computation by 40%
- Memory bandwidth: 1.5TB/s (GPU) vs. 50GB/s (CPU) - GPU necessary for real-time

Technical improvement: 5x throughput increase vs. prior art while using
30% less power. Enables real-time processing that was previously impossible.
```

**Why good?**
- Specific hardware (NVIDIA A100)
- Quantified improvements (50x, 40%, 5x)
- Justifies GPU necessity (computational requirements)
- Technical details (CUDA, tensor cores)
- Alice-compliant (not abstract, hardware-dependent)

## Common Issues

### "Configuration validation failed"
```bash
# Make sure .env file exists
ls -la .env

# Check contents
cat .env

# Should show: ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### "No module named 'anthropic'"
```bash
pip install -r requirements.txt
```

### "Figure generation failed"
This is non-critical. Figures will be skipped but patent will still be generated.

To fix:
```bash
pip install matplotlib graphviz
```

### Low Alice Compliance Score
Make your description more hardware-specific:
- Add GPU specifications
- Explain why GPU is NECESSARY
- Include computational complexity
- Quantify improvements

## Next Steps

1. **Review Generated Patent**: Open the `.docx` or `.md` file
2. **Check Alice Compliance**: Look for the score in the output
3. **Iterate**: If score is low, provide more hardware details
4. **Consult Attorney**: Have a patent attorney review before filing

## Need Help?

- **Full Documentation**: See `README.md`
- **Architecture**: See `ARCHITECTURE.md`
- **Examples**: Run `python example.py`
- **Issues**: https://github.com/ntuee10/patents-public-data/issues

---

**Ready to generate your patent? Run:**
```bash
python orchestrator.py
```
