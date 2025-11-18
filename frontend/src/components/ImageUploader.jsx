import React, { useRef, useState } from 'react';
import { Upload, X, Image, Sparkles } from 'lucide-react';
import { Button } from './ui/button';
import { cn } from '../lib/utils';

export const ImageUploader = ({ onUpload, loading }) => {
  const [dragActive, setDragActive] = useState(false);
  const [preview, setPreview] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const inputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file) => {
    if (!file.type.startsWith('image/')) {
      alert('Please upload an image file');
      return;
    }
    
    setSelectedFile(file);
    
    const reader = new FileReader();
    reader.onload = (e) => {
      setPreview(e.target.result);
    };
    reader.readAsDataURL(file);
  };

  const handleSubmit = () => {
    if (selectedFile) {
      onUpload(selectedFile);
    }
  };

  const handleClear = () => {
    setPreview(null);
    setSelectedFile(null);
    if (inputRef.current) {
      inputRef.current.value = '';
    }
  };

  return (
    <div className="w-full">
      {!preview ? (
        <div
          className={cn(
            "relative border-2 border-dashed rounded-xl p-12 transition-all duration-300 cursor-pointer group",
            dragActive 
              ? "border-primary bg-primary/10 scale-105" 
              : "border-border hover:border-primary/50 hover:bg-accent/50 hover:scale-[1.02]",
            loading && "opacity-50 pointer-events-none"
          )}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
        >
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            onChange={handleChange}
            className="hidden"
            disabled={loading}
          />
          
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-teal-100 dark:bg-teal-900/30 mb-6 group-hover:scale-110 transition-transform duration-300">
              <Upload className="w-10 h-10 text-teal-600 dark:text-teal-400 animate-bounce-subtle" />
            </div>
            <h3 className="text-2xl font-bold mb-3 text-gray-900 dark:text-gray-100">Drop your math problem here</h3>
            <p className="text-base text-gray-700 dark:text-gray-300 mb-6 font-medium">Drag & drop or click to browse</p>
            <Button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                inputRef.current?.click();
              }}
              disabled={loading}
              size="lg"
              className="bg-teal-600 hover:bg-teal-700 dark:bg-teal-500 dark:hover:bg-teal-600 text-white font-semibold px-8 py-6 text-lg shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-105"
            >
              <Image className="w-5 h-5 mr-2" />
              Choose Image
            </Button>
            <div className="mt-6 flex items-center justify-center gap-2 text-sm text-gray-700 dark:text-gray-300 font-medium">
              <Sparkles className="w-4 h-4 text-teal-600 dark:text-teal-400" />
              <span>JPG, PNG, WebP, HEIC - Max 10MB</span>
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-6 animate-fade-in">
          <div className="relative rounded-xl overflow-hidden border-2 border-primary/30 shadow-xl group">
            <img src={preview} alt="Preview" className="w-full max-h-96 object-contain bg-gradient-to-br from-muted to-accent" />
            {!loading && (
              <button
                onClick={handleClear}
                className="absolute top-3 right-3 p-2.5 rounded-full bg-red-600 hover:bg-red-700 backdrop-blur-sm text-white transition-all hover:scale-110 shadow-lg"
                disabled={loading}
              >
                <X className="w-5 h-5" />
              </button>
            )}
            {loading && (
              <div className="absolute inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-16 w-16 border-4 border-teal-500 border-t-transparent mb-4"></div>
                  <p className="text-white font-semibold text-lg">Analyzing problem...</p>
                  <p className="text-white/70 text-sm mt-2">This may take a few seconds</p>
                </div>
              </div>
            )}
          </div>
          <Button
            onClick={handleSubmit}
            disabled={loading}
            className="w-full bg-teal-600 hover:bg-teal-700 dark:bg-teal-500 dark:hover:bg-teal-600 text-white font-bold text-lg px-8 py-7 shadow-xl hover:shadow-2xl transition-all duration-300 hover:scale-[1.02]"
            size="lg"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent mr-3"></div>
                Processing with AI...
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5 mr-2" />
                Solve This Problem
              </>
            )}
          </Button>
        </div>
      )}
    </div>
  );
};

export default ImageUploader;
