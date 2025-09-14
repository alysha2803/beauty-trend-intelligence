# PowerPoint Export Instructions

**Generated**: September 12, 2025  
**Source**: phase5_slide_drafts.md  
**Target**: Professional PPTX presentation for L'Oréal judges  

## 🎯 Export Strategy

### **Option 1: Automated Conversion (Recommended)**
```bash
# Using Pandoc (if available)
pandoc phase5_slide_drafts.md -o pitch_deck_draft.pptx --reference-doc=loreal_template.pptx

# Using Marp (if available)  
marp phase5_slide_drafts.md --pptx --output pitch_deck_draft.pptx
```

### **Option 2: Manual Creation**
1. Open PowerPoint/Keynote
2. Create new presentation (16:9 aspect ratio)
3. Apply L'Oréal brand template
4. Copy slide content from phase5_slide_drafts.md
5. Insert visual assets from artifacts/visuals/

## 📊 Visual Asset Integration

### **Required Images** (Insert at specified slides)
- **Slide 6**: `artifacts/visuals/01_data_pipeline.png`
- **Slide 7**: Live demo (backup: `trend_analysis_skincare.png`)
- **Slide 8**: `artifacts/visuals/02_trend_decay_demo.png`
- **Slide 11**: `artifacts/visuals/03_demographics_pie.png` + `segment_distributions.png`
- **Slide 13**: `artifacts/visuals/correlation_heatmap.png`

### **Dashboard Mockup** (Optional)
- **Slide 7**: `artifacts/visuals/04_dashboard_mockup.png` (if live demo fails)

## 🎨 Design Guidelines

### **L'Oréal Brand Colors**
- **Primary**: #FF6B6B (L'Oréal Red)
- **Secondary**: #4ECDC4 (Teal), #45B7D1 (Blue)
- **Accent**: #96CEB4 (Green), #FFEAA7 (Yellow)
- **Background**: Clean white with subtle gradients

### **Typography**
- **Headers**: Bold sans-serif (Helvetica/Arial)
- **Body**: Regular sans-serif, 18-24pt for readability
- **Emphasis**: Bold for key metrics and statistics

### **Layout Consistency**
- **Margins**: 1-inch on all sides
- **Alignment**: Left-aligned text, centered visuals
- **Spacing**: Consistent line spacing and bullet indentation

## 🎬 Live Demo Integration

### **Slide 7 Setup**
1. **Primary**: Live screen sharing of http://localhost:8080
2. **Backup**: Static screenshots in artifacts/visuals/
3. **Demo Script**: 
   - "Let me show you our AI system in action..."
   - Navigate to trending keywords
   - Click "skincare" trend for analysis
   - Show Prophet forecasting and recommendations

### **Technical Requirements**
- Ensure system is running: `./start_system.sh`
- Test dashboard responsiveness before presentation
- Have backup slides ready for technical issues

## 📋 Slide-by-Slide Checklist

### **Slide 1: Title**
- [ ] L'Oréal logo integration
- [ ] Professional title formatting
- [ ] Team name and date
- [ ] Beauty industry background image

### **Slide 2: Team**
- [ ] Team member information
- [ ] Expertise highlights
- [ ] Professional layout

### **Slide 3: Problem**
- [ ] Industry statistics prominent
- [ ] Pain points clearly listed
- [ ] Visual impact (charts/infographics)

### **Slide 4: Vision**
- [ ] Before/after comparison
- [ ] Transformation timeline
- [ ] Clear value proposition

### **Slide 5: Solution**
- [ ] Key features highlighted
- [ ] Performance metrics visible
- [ ] AI/ML technology emphasis

### **Slide 6: Architecture**
- [ ] Insert 01_data_pipeline.png
- [ ] Pipeline stages clearly labeled
- [ ] Technology stack visible

### **Slide 7: Live Demo**
- [ ] Live demo prepared
- [ ] Backup screenshots ready
- [ ] Demo script practiced

### **Slide 8: Forecasting**
- [ ] Insert 02_trend_decay_demo.png
- [ ] Accuracy metrics prominent
- [ ] Business intelligence clear

### **Slide 9: Multi-Modal**
- [ ] Audio/NLP/demographic features
- [ ] Technology integration shown
- [ ] Future capabilities mentioned

### **Slide 10: Product Matching**
- [ ] L'Oréal products featured
- [ ] Matching algorithm explained
- [ ] Business value clear

### **Slide 11: Demographics**
- [ ] Insert 03_demographics_pie.png
- [ ] Insert segment_distributions.png
- [ ] Marketing implications clear

### **Slide 12: ROI**
- [ ] Financial metrics prominent
- [ ] ROI calculation visible
- [ ] Competitive advantage clear

### **Slide 13: Technical**
- [ ] Performance metrics shown
- [ ] Scalability emphasized
- [ ] Insert correlation_heatmap.png

### **Slide 14: Roadmap**
- [ ] Future phases outlined
- [ ] Expansion opportunities
- [ ] Strategic vision clear

### **Slide 15: Ask**
- [ ] Investment ask clear
- [ ] Partnership benefits
- [ ] Next steps outlined
- [ ] Contact information

## 🔧 Technical Validation

### **Pre-Presentation Checklist**
- [ ] All visual assets generated and accessible
- [ ] Live demo system tested and running
- [ ] Backup slides prepared for technical issues
- [ ] Presentation timing practiced (5-7 minutes)
- [ ] Q&A preparation completed

### **File Deliverables**
- [ ] `pitch_deck_draft.pptx` - Main presentation file
- [ ] `artifacts/visuals/*.png` - All visual assets
- [ ] `phase5_slide_drafts.md` - Source content
- [ ] Demo system ready at http://localhost:8080

## 🎯 Presentation Tips

### **Opening (30 seconds)**
- Strong hook: "$500B industry losing millions"
- Establish credibility quickly
- Set expectation for live demo

### **Demo (2 minutes)**
- Practice smooth navigation
- Highlight key AI insights
- Show real business value

### **Closing (30 seconds)**
- Clear investment ask
- Emphasize partnership opportunity
- Strong call to action

### **Q&A Preparation**
- Technical implementation details
- Scalability and deployment
- ROI calculations and assumptions
- Competitive differentiation

---

**Export Status**: ✅ Instructions complete, ready for PPTX creation  
**Next Step**: Create professional PowerPoint presentation using these guidelines
