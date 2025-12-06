import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Download, Play, ChevronLeft, ChevronRight, CheckCircle2, Sparkles } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import StepCard from '../components/StepCard';
import { generatePDF } from '../utils/pdfGenerator';
import { toast } from 'sonner';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const SolutionPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [solution, setSolution] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentStep, setCurrentStep] = useState(0);
  const [viewMode, setViewMode] = useState('all'); // 'all' or 'single'
  const [videoStatus, setVideoStatus] = useState('pending');
  const [videoUrl, setVideoUrl] = useState(null);

  useEffect(() => {
    fetchSolution();
  }, [id]);

  // Poll for video status
  useEffect(() => {
    if (videoStatus === 'generating') {
      const interval = setInterval(checkVideoStatus, 3000); // Check every 3 seconds
      return () => clearInterval(interval);
    }
  }, [videoStatus]);

  const checkVideoStatus = async () => {
    try {
      const response = await axios.get(`${API}/video-status/${id}`);
      setVideoStatus(response.data.video_status);
      if (response.data.video_status === 'ready') {
        setVideoUrl(`${BACKEND_URL}${response.data.video_url}`);
      }
    } catch (error) {
      console.error('Error checking video status:', error);
    }
  };

  const fetchSolution = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/solution/${id}`);
      
      // Transform backend data to match frontend structure
      const transformedData = {
        id: response.data.id,
        problem: response.data.problem_text,
        confidence: response.data.confidence,
        solution: {
          steps: response.data.solution.steps,
          finalAnswer: response.data.solution.final_answer,
          verification: response.data.solution.verification
        },
        timestamp: response.data.created_at,
        imageUrl: response.data.image_url
      };
      
      setSolution(transformedData);
      
      // Set video status and URL
      console.log('Video data:', response.data.video_status, response.data.video_url);
      setVideoStatus(response.data.video_status || 'pending');
      if (response.data.video_url) {
        const fullVideoUrl = `${BACKEND_URL}${response.data.video_url}`;
        console.log('Setting video URL:', fullVideoUrl);
        setVideoUrl(fullVideoUrl);
      }
    } catch (error) {
      console.error('Error fetching solution:', error);
      toast.error('Solution not found');
      navigate('/');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-background via-accent/30 to-background flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading solution...</p>
        </div>
      </div>
    );
  }

  if (!solution) return null;

  const handleExportPDF = async () => {
    try {
      await generatePDF(solution);
      toast.success('PDF exported successfully!');
    } catch (error) {
      toast.error('Failed to export PDF');
      console.error(error);
    }
  };

  const handleSolveAnother = () => {
    navigate('/');
  };

  const totalSteps = solution.solution.steps.length;
  const progressPercentage = viewMode === 'single' ? ((currentStep + 1) / totalSteps) * 100 : 100;

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-accent/30 to-background">
      {/* Header */}
      <header className="border-b border-border/40 bg-card/80 backdrop-blur-md sticky top-0 z-10 shadow-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <Button
              variant="ghost"
              onClick={() => navigate('/')}
              className="gap-2 hover:bg-primary/10 hover:text-primary transition-all"
            >
              <ArrowLeft className="w-4 h-4" />
              Back to Home
            </Button>
            <div className="flex gap-2">
              <Button
                variant="outline"
                onClick={() => setViewMode(viewMode === 'all' ? 'single' : 'all')}
                className="gap-2 border-primary/30 hover:border-primary hover:bg-primary/5"
              >
                {viewMode === 'all' ? '📖 Single Step' : '📚 All Steps'}
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="max-w-5xl mx-auto">
          {/* Extracted Problem */}
          <Card className="p-8 md:p-10 shadow-xl border-primary/20 mb-8 bg-gradient-to-br from-card via-card to-primary/5 hover:shadow-2xl transition-shadow duration-300">
            <div className="flex items-start gap-3 mb-4">
              <div className="p-2 rounded-lg bg-primary/10">
                <Sparkles className="w-6 h-6 text-primary" />
              </div>
              <div>
                <h2 className="text-2xl font-bold">Extracted Problem</h2>
                <p className="text-sm text-muted-foreground">AI-powered problem recognition</p>
              </div>
            </div>
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
              <div className="flex-1">
                <div className="p-6 rounded-xl bg-accent/50 border-2 border-primary/20 mb-4">
                  <p className="text-3xl md:text-4xl font-bold text-primary">{solution.problem}</p>
                </div>
                <div className="flex items-center gap-3">
                  <Badge variant="secondary" className="bg-green-500/10 text-green-700 dark:text-green-400 border-green-500/20 px-4 py-2">
                    <CheckCircle2 className="w-4 h-4 mr-2" />
                    {(solution.confidence * 100).toFixed(0)}% Confidence
                  </Badge>
                  <span className="text-sm text-muted-foreground">
                    Processed at {new Date(solution.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              </div>
            </div>
          </Card>

          {/* Step-by-Step Solution */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6 flex-wrap gap-4">
              <div>
                <h2 className="text-2xl md:text-3xl font-bold flex items-center gap-3">
                  <span className="text-3xl">🎯</span>
                  Step-by-Step Solution
                </h2>
                <p className="text-sm text-muted-foreground mt-1">Follow along with detailed explanations</p>
              </div>
              {viewMode === 'single' && (
                <div className="flex items-center gap-3 bg-accent/50 px-4 py-2 rounded-full border border-primary/20">
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
                    disabled={currentStep === 0}
                    className="h-8 w-8 hover:bg-primary/10 hover:text-primary"
                  >
                    <ChevronLeft className="w-5 h-5" />
                  </Button>
                  <span className="text-sm font-bold text-primary px-3">
                    Step {currentStep + 1} / {totalSteps}
                  </span>
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => setCurrentStep(Math.min(totalSteps - 1, currentStep + 1))}
                    disabled={currentStep === totalSteps - 1}
                    className="h-8 w-8 hover:bg-primary/10 hover:text-primary"
                  >
                    <ChevronRight className="w-5 h-5" />
                  </Button>
                </div>
              )}
            </div>

            {viewMode === 'single' && (
              <div className="mb-6">
                <Progress value={progressPercentage} className="h-3 bg-accent" />
                <p className="text-xs text-muted-foreground text-center mt-2">
                  {Math.round(progressPercentage)}% Complete
                </p>
              </div>
            )}

            {viewMode === 'all' ? (
              <div className="space-y-4">
                {solution.solution.steps.map((step, idx) => (
                  <StepCard key={idx} step={step} stepNumber={idx + 1} />
                ))}
              </div>
            ) : (
              <StepCard 
                step={solution.solution.steps[currentStep]} 
                stepNumber={currentStep + 1}
                highlighted
              />
            )}
          </div>

          {/* Final Answer */}
          <Card className="p-8 shadow-medium bg-accent/50 border-primary/20 mb-8">
            <h2 className="text-2xl font-bold mb-4">Final Answer</h2>
            <div className="bg-card p-6 rounded-lg border-2 border-primary/30 mb-4">
              <p className="text-4xl font-bold text-center text-primary">
                {solution.solution.finalAnswer}
              </p>
            </div>
            {solution.solution.verification && (
              <div className="border-l-4 border-primary pl-4 py-2">
                <h3 className="font-semibold text-sm mb-2">Verification:</h3>
                <p className="text-sm text-muted-foreground">{solution.solution.verification}</p>
              </div>
            )}
          </Card>

          {/* Video Tutorial Section */}
          <Card className="p-8 shadow-medium border-primary/10 mb-8">
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0">
                <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center">
                  <Play className="w-6 h-6 text-primary" />
                </div>
              </div>
              <div className="flex-1">
                <h3 className="text-xl font-bold mb-2">Video Solution Tutorial</h3>
                <p className="text-muted-foreground mb-4">
                  An animated video tutorial demonstrating this solution step-by-step. 
                  The video includes visual animations and equation transformations.
                </p>
                
                {videoStatus === 'generating' && (
                  <div className="bg-accent rounded-lg p-8 text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
                    <p className="text-sm font-medium mb-2">Generating video...</p>
                    <p className="text-xs text-muted-foreground">
                      This may take a minute. The video will appear automatically when ready.
                    </p>
                  </div>
                )}
                
                {videoStatus === 'ready' && videoUrl && (
                  <div className="bg-black rounded-lg overflow-hidden">
                    <video 
                      key={videoUrl}
                      controls 
                      autoPlay
                      className="w-full"
                      src={videoUrl}
                      preload="auto"
                      playsInline
                      crossOrigin="anonymous"
                      onLoadedData={() => console.log('Video loaded successfully')}
                      onError={(e) => {
                        console.error('Video load error:', e);
                        console.error('Video URL:', videoUrl);
                        console.error('Error details:', e.target.error);
                      }}
                    >
                      Your browser does not support the video tag.
                    </video>
                  </div>
                )}
                
                {videoStatus === 'failed' && (
                  <div className="bg-destructive/10 rounded-lg p-6 text-center">
                    <p className="text-destructive font-medium">
                      Video generation failed. Please try again later.
                    </p>
                  </div>
                )}
                
                {videoStatus === 'pending' && (
                  <div className="bg-muted rounded-lg p-8 text-center">
                    <Play className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
                    <p className="text-sm text-muted-foreground">Video will be generated shortly...</p>
                  </div>
                )}
              </div>
            </div>
          </Card>

          {/* Actions */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              size="lg"
              onClick={handleSolveAnother}
              className="gap-2 bg-card text-foreground hover:bg-muted border border-primary/20"
            >
              Solve Another Problem
            </Button>
            <Button
              size="lg"
              onClick={handleExportPDF}
              className="gap-2 bg-primary hover:bg-primary-dark"
            >
              <Download className="w-5 h-5" />
              Export as PDF
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
};

export default SolutionPage;
