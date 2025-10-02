from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, START, END
import os
import subprocess
import sys
import tempfile

class VideoProcessingState(TypedDict):
    video_url: str
    video_path: Optional[str]
    transcript: Optional[str]
    important_segments: Optional[List[dict]]
    segment_files: Optional[List[str]]
    teaser_video_path: Optional[str]
    error: Optional[str]

# Node 1: Download Video
def download_video_node(state: VideoProcessingState) -> VideoProcessingState:
    try:
        import yt_dlp
        video_url = state['video_url']
        output_path = "./downloads"
        
        if not os.path.exists(output_path):
            os.makedirs(output_path)

        ydl_opts = {'format': 'best', 'outtmpl': f"{output_path}/%(title)s.%(ext)s"}
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            video_path = ydl.prepare_filename(info)
            
        state['video_path'] = video_path
        print("✅ Download completed!")
        
    except Exception as e:
        state['error'] = f"Download failed: {str(e)}"
    
    return state

# Node 2: Extract Transcript
def extract_transcript_node(state: VideoProcessingState) -> VideoProcessingState:
    try:
        if state.get('error'):
            return state
            
        import whisper
        from moviepy import VideoFileClip
        
        video_path = state['video_path']
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            audio_path = temp_audio.name
        
        try:
            video_clip = VideoFileClip(video_path)
            audio_clip = video_clip.audio
            audio_clip.write_audiofile(audio_path)
            audio_clip.close()
            video_clip.close()
            
            model = whisper.load_model("base")
            result = model.transcribe(audio_path)
            state['transcript'] = result["text"]
            print("✅ Transcription completed!")
            
        finally:
            if os.path.exists(audio_path):
                os.unlink(audio_path)
        
    except Exception as e:
        state['error'] = f"Transcription failed: {str(e)}"
    
    return state

# Node 3: Identify Segments (Simple version)
def identify_segments_node(state: VideoProcessingState) -> VideoProcessingState:
    try:
        if state.get('error'):
            return state
            
        # Create simple segments (first 3 minutes, split into 30-second chunks)
        segments = [
            {'start': 0, 'end': 30, 'description': 'Introduction'},
            {'start': 60, 'end': 90, 'description': 'Main point 1'},
            {'start': 120, 'end': 150, 'description': 'Main point 2'},
        ]
        
        state['important_segments'] = segments
        print("✅ Segments identified!")
        
    except Exception as e:
        state['error'] = f"Segment identification failed: {str(e)}"
    
    return state

# Node 4: Cut Segments (FIXED with subclipped)
def cut_video_segments_node(state: VideoProcessingState) -> VideoProcessingState:
    try:
        if state.get('error'):
            return state
            
        from moviepy import VideoFileClip
        
        video_path = state['video_path']
        important_segments = state.get('important_segments', [])
        
        segments_dir = "./segments"
        if not os.path.exists(segments_dir):
            os.makedirs(segments_dir)
        
        segment_files = []
        main_clip = VideoFileClip(video_path)
        
        for i, segment in enumerate(important_segments):
            # FIX: Use subclipped instead of subclip
            segment_clip = main_clip.subclipped(segment['start'], segment['end'])
            segment_filename = f"{segments_dir}/segment_{i+1}.mp4"
            segment_clip.write_videofile(segment_filename)
            segment_clip.close()
            segment_files.append(segment_filename)
        
        main_clip.close()
        state['segment_files'] = segment_files
        print("✅ Segments cut!")
        
    except Exception as e:
        state['error'] = f"Video cutting failed: {str(e)}"
    
    return state

# Node 5: Merge Teaser
def merge_teaser_video_node(state: VideoProcessingState) -> VideoProcessingState:
    try:
        if state.get('error'):
            return state
            
        from moviepy import VideoFileClip, concatenate_videoclips
        
        segment_files = state.get('segment_files', [])
        
        clips = [VideoFileClip(f) for f in segment_files if os.path.exists(f)]
        final_clip = concatenate_videoclips(clips)
        
        output_dir = "./output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        teaser_path = f"{output_dir}/teaser_video.mp4"
        final_clip.write_videofile(teaser_path)
        
        final_clip.close()
        for clip in clips:
            clip.close()
        
        state['teaser_video_path'] = teaser_path
        print("✅ Teaser video created!")
        
    except Exception as e:
        state['error'] = f"Video merging failed: {str(e)}"
    
    return state

# Build the graph
def build_graph():
    graph = StateGraph(VideoProcessingState)
    
    graph.add_node("download", download_video_node)
    graph.add_node("transcribe", extract_transcript_node)
    graph.add_node("identify", identify_segments_node)
    graph.add_node("cut", cut_video_segments_node)
    graph.add_node("merge", merge_teaser_video_node)
    
    graph.add_edge(START, "download")
    graph.add_edge("download", "transcribe")
    graph.add_edge("transcribe", "identify")
    graph.add_edge("identify", "cut")
    graph.add_edge("cut", "merge")
    graph.add_edge("merge", END)
    
    return graph.compile()

# Run the workflow
app = build_graph()

def process_video(url: str):
    initial_state = {
        'video_url': url,
        'video_path': None,
        'transcript': None,
        'important_segments': None,
        'segment_files': None,
        'teaser_video_path': None,
        'error': None
    }
    
    return app.invoke(initial_state)

# Usage
if __name__ == "__main__":
    video_url = "https://www.youtube.com/watch?v=Ma1x7ikpid8"
    result = process_video(video_url)
    
    if result['error']:
        print(f"❌ Failed: {result['error']}")
    else:
        print(f"🎉 Success! Teaser: {result['teaser_video_path']}")