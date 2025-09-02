# Restaurant Agent AI - Dual Frontend Setup

This project now supports **two frontends** running simultaneously:

## 🎨 Frontend Options

### 1. **Streamlit Frontend** (Original)
- **URL**: http://localhost:8501
- **Technology**: Streamlit + Python
- **Features**: Simple, functional interface
- **Start Command**: `python start_frontend.py`

### 2. **Loveable Frontend** (New & Improved)
- **URL**: http://localhost:3000
- **Technology**: React + TypeScript + Tailwind CSS + shadcn/ui
- **Features**: Modern, beautiful UI with enhanced UX
- **Start Command**: `python start_loveable.py`

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+ and npm
- Backend running on http://localhost:8000

### Option 1: Start Both Frontends Together
```bash
python start_both_frontends.py
```

### Option 2: Start Frontends Individually

**Start Streamlit (Original):**
```bash
python start_frontend.py
```

**Start Loveable (New):**
```bash
python start_loveable.py
```

**Start Backend:**
```bash
python run.py
```

## 🔧 Frontend Comparison

| Feature | Streamlit | Loveable |
|---------|-----------|----------|
| **UI Design** | Basic, functional | Modern, beautiful |
| **Responsiveness** | Limited | Fully responsive |
| **Component Library** | Streamlit widgets | shadcn/ui + Tailwind |
| **User Experience** | Simple | Enhanced with animations |
| **Customization** | Limited | Highly customizable |
| **Performance** | Good | Excellent |
| **Mobile Support** | Basic | Full mobile optimization |

## 🎯 Key Features of Loveable Frontend

### ✨ Modern Design
- Beautiful hero section with gradient backgrounds
- Professional color scheme and typography
- Smooth animations and transitions

### 🔍 Enhanced Functionality
- Interactive restaurant map view
- Rich restaurant cards with detailed information
- Beautiful menu displays
- Suggestion buttons for quick actions

### 📱 Responsive Layout
- Mobile-first design
- Adaptive components for all screen sizes
- Touch-friendly interface

### 🎨 Component Library
- Built with shadcn/ui components
- Consistent design system
- Accessible and modern UI patterns

## 🔌 API Integration

Both frontends connect to the **same backend API** at `http://localhost:8000`:

- **Chat Endpoint**: `/chat` - Main conversation interface
- **Reservations**: Real-time availability from OpenTable, Resy, etc.
- **Menus**: Standardized menu formats
- **Enrichment**: Enhanced restaurant data from multiple sources

## 🛠️ Development

### Loveable Frontend Structure
```
app/frontend/loveable/
├── src/
│   ├── components/
│   │   ├── RestaurantAgent.tsx    # Main chat interface
│   │   ├── RestaurantCard.tsx     # Restaurant display cards
│   │   ├── MenuDisplay.tsx        # Menu visualization
│   │   └── RestaurantMap.tsx      # Interactive map view
│   ├── pages/
│   │   └── Index.tsx              # Main landing page
│   └── lib/                       # Utility functions
├── package.json                   # Dependencies
└── tailwind.config.ts            # Styling configuration
```

### Customization
- **Colors**: Edit `tailwind.config.ts` for theme changes
- **Components**: Modify components in `src/components/`
- **Styling**: Update CSS classes and Tailwind utilities
- **API**: Modify API calls in `RestaurantAgent.tsx`

## 🚨 Troubleshooting

### Common Issues

**Loveable Frontend Won't Start:**
1. Ensure Node.js and npm are installed
2. Run `npm install` in `app/frontend/loveable/`
3. Check if port 3000 is available

**API Connection Issues:**
1. Verify backend is running on port 8000
2. Check CORS settings in backend
3. Ensure network connectivity

**Port Conflicts:**
- Streamlit: Change port in `start_frontend.py`
- Loveable: Change port in `vite.config.ts`

### Port Configuration

**Streamlit Port**: Edit `start_frontend.py`
```python
"--server.port", "8501"  # Change to desired port
```

**Loveable Port**: Edit `app/frontend/loveable/vite.config.ts`
```typescript
server: {
  port: 3000  // Change to desired port
}
```

## 📱 Access URLs

Once running, access your frontends at:

- **Streamlit**: http://localhost:8501
- **Loveable**: http://localhost:3000
- **Backend API**: http://localhost:8000

## 🎉 Benefits of Dual Frontend Setup

1. **Comparison**: Easily compare both interfaces
2. **Gradual Migration**: Test new frontend while keeping old one
3. **User Choice**: Let users choose their preferred interface
4. **Development**: Develop new features without disrupting existing users
5. **A/B Testing**: Test new UI patterns with real users

## 🔮 Future Plans

- [ ] Add more interactive features to Loveable frontend
- [ ] Implement real-time updates
- [ ] Add user preferences and themes
- [ ] Enhanced mobile experience
- [ ] Progressive Web App (PWA) features

---

**Happy coding! 🚀**

Choose the frontend that best fits your needs, or run both to compare and decide!
