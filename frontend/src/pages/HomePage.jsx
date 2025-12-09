import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, History, Image as ImageIcon, Sparkles, Zap, Video } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';
import HistoryDrawer from '../components/HistoryDrawer';
import ImageUploader from '../components/ImageUploader';
import { toast } from 'sonner';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const HomePage = () => {
  const [historyOpen, setHistoryOpen] = useState(false);
  const [solving, setSolving] = useState(false);
  const [historyCount, setHistoryCount] = useState(0);
  const navigate = useNavigate();

  // Fetch history count on mount
  useEffect(() => {
    fetchHistoryCount();
  }, []);

  const fetchHistoryCount = async () => {
    try {
      const response = await axios.get(`${API}/history`);
      setHistoryCount(response.data.length);
    } catch (error) {
      console.error('Error fetching history count:', error);
    }
  };

  const handleImageUpload = async (imageFile) => {
    setSolving(true);
    try {
      // Create form data
      const formData = new FormData();
      formData.append('file', imageFile);
      
      // Send to backend
      const response = await axios.post(`${API}/solve`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 120000, // 120 second (2 minute) timeout for video generation
      });
      
      toast.success('Problem extracted and solved!');
      
      // Update history count
      setHistoryCount(prev => prev + 1);
      
      // Navigate to solution page
      navigate(`/solution/${response.data.id}`);
    } catch (error) {
      console.error('Full error details:', error);
      console.error('Error response:', error.response);
      console.error('Error message:', error.message);
      
      let errorMessage = 'Failed to process image. Please try again.';
      if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timed out. The image is being processed in the background.';
      } else if (error.response) {
        errorMessage = `Server error: ${error.response.data?.detail || error.response.statusText}`;
      } else if (error.request) {
        errorMessage = 'Cannot connect to server. Please ensure the backend is running.';
      }
      
      toast.error(errorMessage);
    } finally {
      setSolving(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-accent/30 to-background">
      {/* Header */}
      <header className="border-b border-border/40 bg-card/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-3xl md:text-4xl font-bold text-teal-600 dark:text-teal-400">
              Math Visualization Generator
            </h1>
            <p className="text-muted-foreground text-sm mt-1">Upload any math problem and get step-by-step video solutions</p>
          </div>
          <Button
            variant="outline"
            size="lg"
            onClick={() => setHistoryOpen(true)}
            className="gap-2 border-primary/20 hover:border-primary/40 hover:bg-primary/5"
          >
            <History className="w-5 h-5" />
            <span>History ({historyCount})</span>
          </Button>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto">
          {/* Hero Section */}
          <div className="text-center mb-12 animate-fade-in">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-medium mb-6 animate-bounce-subtle">
              <Sparkles className="w-4 h-4" />
              AI-Powered Math Solutions
            </div>
            <h2 className="text-4xl md:text-5xl lg:text-6xl font-bold mb-6 leading-tight">
              <span className="bg-gradient-to-r from-teal-600 via-cyan-600 to-blue-600 dark:from-teal-400 dark:via-cyan-400 dark:to-blue-400 bg-clip-text text-transparent">
                Solve Any Math Problem
              </span>
              <br />
              <span className="text-3xl md:text-4xl lg:text-5xl text-foreground">in Seconds</span>
            </h2>
            <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-8">
              Upload an image of your math problem and get instant step-by-step solutions with video explanations
            </p>
          </div>

          {/* Upload Section */}
          <Card className="shadow-strong border-primary/20 overflow-hidden mb-8 hover:shadow-2xl transition-all duration-300 hover:border-primary/40">
            <div className="p-8 md:p-12 bg-gradient-to-br from-card via-card to-accent/20">
              <ImageUploader onUpload={handleImageUpload} loading={solving} />
              
              <div className="mt-8 text-center">
                <p className="text-sm text-muted-foreground mb-3">Supports all image formats • Handwritten & Printed</p>
                <div className="flex items-center justify-center gap-6 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1">
                    <Zap className="w-3 h-3 text-primary" />
                    Instant Results
                  </span>
                  <span className="flex items-center gap-1">
                    <Video className="w-3 h-3 text-primary" />
                    Video Explanation
                  </span>
                  <span className="flex items-center gap-1">
                    <Sparkles className="w-3 h-3 text-primary" />
                    AI Powered
                  </span>
                </div>
              </div>
            </div>
          </Card>

          {/* Features */}
          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                icon: '📸',
                title: 'Smart Recognition',
                description: 'Advanced AI extracts problems from any image — handwritten, printed, or digital',
                gradient: 'from-blue-500/10 to-cyan-500/10'
              },
              {
                icon: '🧮',
                title: 'Detailed Solutions',
                description: 'Get comprehensive step-by-step explanations with mathematical reasoning',
                gradient: 'from-purple-500/10 to-pink-500/10'
              },
              {
                icon: '🎥',
                title: 'Video Tutorials',
                description: 'Watch animated explanations with professional voice-over narration',
                gradient: 'from-orange-500/10 to-red-500/10'
              }
            ].map((feature, idx) => (
              <Card key={idx} className={`group p-8 hover:shadow-xl transition-all duration-500 hover:-translate-y-2 border-primary/20 relative overflow-hidden cursor-pointer bg-gradient-to-br ${feature.gradient}`}>
                <div className="absolute inset-0 bg-gradient-to-br from-primary/0 to-primary/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                <div className="relative z-10">
                  <div className="text-5xl mb-4 transform group-hover:scale-110 transition-transform duration-500">{feature.icon}</div>
                  <h3 className="font-bold text-xl mb-3 text-foreground group-hover:text-primary transition-colors">{feature.title}</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">{feature.description}</p>
                </div>
              </Card>
            ))}
          </div>

          {/* Supported Topics */}
          <Card className="mt-12 p-10 bg-gradient-to-br from-accent/30 via-accent/50 to-accent/30 border-primary/20 shadow-lg">
            <div className="text-center mb-6">
              <h3 className="text-2xl font-bold mb-2">Comprehensive Coverage</h3>
              <p className="text-muted-foreground">Supporting all major mathematical disciplines</p>
            </div>
            <div className="flex flex-wrap gap-3 justify-center">
              {['Arithmetic', 'Algebra', 'Geometry', 'Trigonometry', 'Calculus', 'Statistics', 'Linear Algebra', 'Probability', 'Differential Equations', 'Number Theory'].map((topic, idx) => (
                <span 
                  key={topic} 
                  className="px-5 py-2.5 bg-card rounded-full text-sm font-semibold border-2 border-primary/30 hover:border-primary hover:bg-primary/5 transition-all duration-300 hover:scale-105 cursor-default shadow-sm"
                  style={{ animationDelay: `${idx * 50}ms` }}
                >
                  {topic}
                </span>
              ))}
            </div>
          </Card>
        </div>
      </main>

      {/* History Drawer */}
      <HistoryDrawer open={historyOpen} onOpenChange={setHistoryOpen} />
    </div>
  );
};

export default HomePage;
