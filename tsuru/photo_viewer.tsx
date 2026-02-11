import React, { useState, useEffect } from 'react';
import { ChevronLeft, ChevronRight, ZoomIn, ZoomOut, RotateCw, Trash2, FolderOpen } from 'lucide-react';

export default function PhotoViewer() {
  const [images, setImages] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);

  const handleFileSelect = (e) => {
    const files = Array.from(e.target.files);
    const imageFiles = files.filter(file => file.type.startsWith('image/'));
    
    const imagePromises = imageFiles.map(file => {
      return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = (e) => {
          resolve({
            url: e.target.result,
            name: file.name,
            size: file.size,
            type: file.type
          });
        };
        reader.readAsDataURL(file);
      });
    });

    Promise.all(imagePromises).then(loadedImages => {
      setImages(loadedImages);
      setCurrentIndex(0);
      setZoom(1);
      setRotation(0);
    });
  };

  const goNext = () => {
    if (currentIndex < images.length - 1) {
      setCurrentIndex(currentIndex + 1);
      setZoom(1);
      setRotation(0);
    }
  };

  const goPrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
      setZoom(1);
      setRotation(0);
    }
  };

  const handleZoomIn = () => setZoom(Math.min(zoom + 0.25, 3));
  const handleZoomOut = () => setZoom(Math.max(zoom - 0.25, 0.5));
  const handleRotate = () => setRotation((rotation + 90) % 360);
  
  const handleDelete = () => {
    const newImages = images.filter((_, idx) => idx !== currentIndex);
    setImages(newImages);
    if (currentIndex >= newImages.length && newImages.length > 0) {
      setCurrentIndex(newImages.length - 1);
    }
    setZoom(1);
    setRotation(0);
  };

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (images.length === 0) return;
      
      switch(e.key) {
        case 'ArrowRight':
          goNext();
          break;
        case 'ArrowLeft':
          goPrev();
          break;
        case '+':
        case '=':
          handleZoomIn();
          break;
        case '-':
          handleZoomOut();
          break;
        case 'r':
        case 'R':
          handleRotate();
          break;
        case 'Delete':
          handleDelete();
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [images, currentIndex, zoom, rotation]);

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <div className="h-screen w-full bg-gray-900 flex flex-col">
      {/* Header */}
      <div className="bg-gray-800 p-4 flex items-center justify-between border-b border-gray-700">
        <div className="flex items-center gap-4">
          <h1 className="text-white text-xl font-semibold">写真ビューアー</h1>
          <label className="cursor-pointer bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 transition-colors">
            <FolderOpen size={20} />
            <span>写真を開く</span>
            <input
              type="file"
              multiple
              accept="image/*"
              onChange={handleFileSelect}
              className="hidden"
            />
          </label>
        </div>
        
        {images.length > 0 && (
          <div className="text-gray-300 text-sm">
            {currentIndex + 1} / {images.length}
          </div>
        )}
      </div>

      {/* Main Content */}
      {images.length === 0 ? (
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <FolderOpen size={64} className="text-gray-600 mx-auto mb-4" />
            <p className="text-gray-400 text-lg mb-2">写真を選択してください</p>
            <p className="text-gray-500 text-sm">複数の画像ファイルを選択できます</p>
          </div>
        </div>
      ) : (
        <>
          {/* Image Display */}
          <div className="flex-1 flex items-center justify-center overflow-hidden relative">
            <img
              src={images[currentIndex].url}
              alt={images[currentIndex].name}
              className="max-w-full max-h-full object-contain transition-transform duration-200"
              style={{
                transform: `scale(${zoom}) rotate(${rotation}deg)`
              }}
            />
            
            {/* Navigation Arrows */}
            {currentIndex > 0 && (
              <button
                onClick={goPrev}
                className="absolute left-4 bg-black bg-opacity-50 hover:bg-opacity-70 text-white p-3 rounded-full transition-all"
              >
                <ChevronLeft size={32} />
              </button>
            )}
            
            {currentIndex < images.length - 1 && (
              <button
                onClick={goNext}
                className="absolute right-4 bg-black bg-opacity-50 hover:bg-opacity-70 text-white p-3 rounded-full transition-all"
              >
                <ChevronRight size={32} />
              </button>
            )}
          </div>

          {/* Controls */}
          <div className="bg-gray-800 p-4 border-t border-gray-700">
            <div className="flex items-center justify-between max-w-4xl mx-auto">
              {/* Image Info */}
              <div className="text-gray-300 text-sm">
                <div className="font-medium">{images[currentIndex].name}</div>
                <div className="text-gray-500">{formatFileSize(images[currentIndex].size)}</div>
              </div>

              {/* Control Buttons */}
              <div className="flex items-center gap-2">
                <button
                  onClick={handleZoomOut}
                  className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded transition-colors"
                  title="ズームアウト (-)"
                >
                  <ZoomOut size={20} />
                </button>
                
                <span className="text-white text-sm min-w-16 text-center">
                  {Math.round(zoom * 100)}%
                </span>
                
                <button
                  onClick={handleZoomIn}
                  className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded transition-colors"
                  title="ズームイン (+)"
                >
                  <ZoomIn size={20} />
                </button>
                
                <div className="w-px h-6 bg-gray-600 mx-2"></div>
                
                <button
                  onClick={handleRotate}
                  className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded transition-colors"
                  title="回転 (R)"
                >
                  <RotateCw size={20} />
                </button>
                
                <button
                  onClick={handleDelete}
                  className="bg-red-600 hover:bg-red-700 text-white p-2 rounded transition-colors"
                  title="削除 (Delete)"
                >
                  <Trash2 size={20} />
                </button>
              </div>
            </div>

            {/* Keyboard Shortcuts */}
            <div className="text-gray-500 text-xs text-center mt-3">
              ← → : 前後の写真 | + - : ズーム | R : 回転 | Delete : 削除
            </div>
          </div>
        </>
      )}
    </div>
  );
}