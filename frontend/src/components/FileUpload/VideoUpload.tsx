import React, { useState } from 'react';
import { Upload, message, Progress } from 'antd';
import { InboxOutlined } from '@ant-design/icons';
import type { UploadProps } from 'antd';
import { uploadVideo } from '@/api/file';

const { Dragger } = Upload;

interface VideoUploadProps {
  value?: string;
  onChange?: (url: string) => void;
  maxSize?: number; // MB
}

const VideoUpload: React.FC<VideoUploadProps> = ({
  value,
  onChange,
  maxSize = 50
}) => {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const beforeUpload = (file: File) => {
    const isVideo = file.type.startsWith('video/');
    if (!isVideo) {
      message.error('只能上传视频文件！');
      return false;
    }

    const isLtMaxSize = file.size / 1024 / 1024 < maxSize;
    if (!isLtMaxSize) {
      message.error(`视频大小不能超过 ${maxSize}MB！`);
      return false;
    }

    return true;
  };

  const handleUpload: UploadProps['customRequest'] = async ({ file, onSuccess, onError }) => {
    setUploading(true);
    setProgress(0);

    try {
      const res = await uploadVideo(file as File);
      message.success('视频上传成功');
      onChange?.(res.data.url);
      onSuccess?.(res.data);
      setProgress(100);
    } catch (error) {
      message.error('视频上传失败');
      onError?.(error as Error);
    } finally {
      setTimeout(() => {
        setUploading(false);
        setProgress(0);
      }, 1000);
    }
  };

  return (
    <div>
      <Dragger
        name="file"
        multiple={false}
        beforeUpload={beforeUpload}
        customRequest={handleUpload}
        showUploadList={false}
      >
        <p className="ant-upload-drag-icon">
          <InboxOutlined />
        </p>
        <p className="ant-upload-text">点击或拖拽视频到此区域上传</p>
        <p className="ant-upload-hint">
          支持 mp4, avi, mov 等格式，最大 {maxSize}MB
        </p>
      </Dragger>

      {uploading && (
        <div style={{ marginTop: 16 }}>
          <Progress percent={progress} status="active" />
        </div>
      )}

      {value && !uploading && (
        <div style={{ marginTop: 16 }}>
          <video
            src={value}
            controls
            style={{ width: '100%', maxHeight: 400 }}
          />
        </div>
      )}
    </div>
  );
};

export default VideoUpload;