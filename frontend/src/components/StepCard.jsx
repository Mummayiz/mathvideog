import React from 'react';
import { Card } from './ui/card';
import { Badge } from './ui/badge';
import { CheckCircle2, Lightbulb } from 'lucide-react';
import { cn } from '../lib/utils';

export const StepCard = ({ step, stepNumber, highlighted = false }) => {
  return (
    <Card 
      className={cn(
        "p-6 md:p-8 transition-all duration-300 animate-slide-in-up hover:shadow-xl group relative overflow-hidden",
        highlighted 
          ? "border-primary/50 shadow-xl bg-gradient-to-br from-primary/5 to-primary/10 scale-[1.02]" 
          : "border-primary/20 hover:border-primary/40 hover:-translate-y-1"
      )}
      style={{ animationDelay: `${stepNumber * 0.1}s` }}
    >
      {/* Gradient overlay on hover */}
      <div className="absolute inset-0 bg-gradient-to-br from-primary/0 to-primary/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
      
      <div className="flex gap-6 relative z-10">
        <div className="flex-shrink-0">
          <Badge 
            className={cn(
              "w-14 h-14 rounded-2xl flex items-center justify-center text-lg font-bold shadow-lg transition-all duration-300",
              highlighted 
                ? "bg-gradient-to-br from-primary to-primary-dark text-primary-foreground scale-110 animate-pulse-glow" 
                : "bg-gradient-to-br from-primary/10 to-primary/20 text-primary border-2 border-primary/30 group-hover:scale-110"
            )}
          >
            {stepNumber}
          </Badge>
        </div>
        <div className="flex-1 space-y-4">
          <div className="flex items-start gap-3">
            <CheckCircle2 className={cn(
              "w-5 h-5 mt-1 flex-shrink-0",
              highlighted ? "text-primary" : "text-muted-foreground"
            )} />
            <h3 className="font-bold text-xl text-foreground leading-tight">{step.description}</h3>
          </div>
          
          <div className="bg-gradient-to-br from-accent/50 to-accent/30 rounded-xl p-5 border-2 border-primary/20 shadow-inner">
            <p className="text-2xl md:text-3xl font-mono font-bold text-primary break-all">
              {step.equation}
            </p>
          </div>
          
          {step.reasoning && (
            <div className="flex gap-3 items-start bg-muted/30 rounded-lg p-4 border-l-4 border-primary/50">
              <Lightbulb className="w-5 h-5 text-primary flex-shrink-0 mt-0.5" />
              <p className="text-sm text-foreground leading-relaxed">
                <span className="font-semibold text-primary">Why: </span>
                {step.reasoning}
              </p>
            </div>
          )}
        </div>
      </div>
    </Card>
  );
};

export default StepCard;
