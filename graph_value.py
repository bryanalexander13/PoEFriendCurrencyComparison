import pandas as pd
import plotly.graph_objects as go
import io

def return_graph_img(records: dict[list], user_dict:dict) -> io.BytesIO:

    df = pd.DataFrame.from_records(records)
    df['datetime'] = pd.to_datetime(df['datetime'])
    df.sort_values(inplace=True,by=['datetime'])
    data = []
    for user in df['id'].unique():
        temp_df = df[df['id']==user]
        trace = go.Scatter(x=temp_df['datetime'], y=temp_df['value'], name=user_dict[user]['name'])
        data.append(trace)
    layout = go.Layout(title=dict(text='Stash Value', x=.5), legend=dict(title='Name', visible=True), yaxis=dict(title='Div'), xaxis=dict(title='Date', tickformat="%Y-%m-%d", dtick='D1'))
    fig = go.Figure(data=data, layout=layout)

    png_bytes = fig.to_image(format="png")
    image = io.BytesIO(png_bytes)
    return image
