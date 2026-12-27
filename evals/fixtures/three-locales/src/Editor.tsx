export const Editor = () => {
  const { t } = useTranslation();
  return <div><h2>Edit your post</h2><button>{t("editor.save")}</button><button>{t("editor.cancel")}</button></div>;
};
