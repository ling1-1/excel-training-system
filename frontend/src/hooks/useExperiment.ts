import { useState, useEffect } from 'react';
import { message } from 'antd';
import { Experiment } from '@/types';
import { getExperiments } from '@/api/experiment';

export const useExperimentList = (autoLoad: boolean = true) => {
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);

  const loadExperiments = async (params?: {
    page?: number;
    page_size?: number;
    status?: string;
  }) => {
    setLoading(true);
    try {
      const res = await getExperiments({
        page: params?.page || page,
        page_size: params?.page_size || pageSize,
        status: params?.status,
      });

      setExperiments(res.data.items);
      setTotal(res.data.total);

      if (params?.page) setPage(params.page);
      if (params?.page_size) setPageSize(params.page_size);
    } catch (error) {
      message.error('加载实验列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (autoLoad) {
      loadExperiments();
    }
  }, [autoLoad]);

  return {
    experiments,
    loading,
    total,
    page,
    pageSize,
    loadExperiments,
    reload: () => loadExperiments({ page, page_size: pageSize }),
  };
};